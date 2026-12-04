"""Coordinate ObjectDB readers and writers across Plypper processes."""

from contextlib import contextmanager
from time import monotonic, sleep

from .locking import acquire
from .numeric import NUMERIC_TYPES
from .objectdb import get
from .objectdb_recovery import objectdb_recover, recovery_path
from .storage import FilePaths


class WriterBusy(ValueError):
    pass


class ObjectDbConcurrency:
    def __init__(self, database):
        self.database = database
        directory = FilePaths.native(get(database, "DBPATH") or "").resolve()
        self.writer_path = directory / ".plypper-objectdb-writer.lock"
        self.publish_path = directory / ".plypper-objectdb-publish.lock"
        self.writer = None
        self.view_mode = None
        self.journal = recovery_path(database)

    def begin_write(self):
        if self.writer is not None:
            return
        timeout = get(self.database, "NTIMEOUT")
        deadline = monotonic() + (max(0, float(timeout)) if type(timeout) in NUMERIC_TYPES else 0)
        while True:
            self.writer = acquire(self.writer_path)
            if self.writer is not None:
                return
            remaining = deadline - monotonic()
            if remaining <= 0:
                raise WriterBusy("Another session holds the ObjectDB write lock")
            sleep(min(0.025, remaining))

    def end_write(self):
        if self.writer is not None:
            self.writer.close()
            self.writer = None

    @contextmanager
    def write(self):
        if self.writer is not None:
            yield
        else:
            self.begin_write()
            try:
                yield
            finally:
                self.end_write()

    @contextmanager
    def view(self, *, exclusive=False):
        if self.view_mode is not None:
            if exclusive and self.view_mode != "exclusive":
                raise RuntimeError("Cannot publish an ObjectDB write from a read view")
            yield
            return
        while True:
            with acquire(self.publish_path, shared=not exclusive, wait=True):
                if exclusive or not self.journal.is_file():
                    self.view_mode = "exclusive" if exclusive else "shared"
                    try:
                        if exclusive:
                            objectdb_recover(self.database)
                        yield
                    finally:
                        self.view_mode = None
                    return
            # The prior owner died while publishing. Promote outside the shared lease.
            with self.view(exclusive=True):
                pass
