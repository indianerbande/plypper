"""Process locks for DBF files whose contents may be atomically replaced."""

from contextlib import contextmanager
import os


if os.name == "nt":
    import ctypes
    from ctypes import wintypes
    import msvcrt

    class Overlapped(ctypes.Structure):
        _fields_ = [("Internal", ctypes.c_size_t), ("InternalHigh", ctypes.c_size_t),
                    ("Offset", wintypes.DWORD), ("OffsetHigh", wintypes.DWORD), ("hEvent", wintypes.HANDLE)]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    lock_file = kernel32.LockFileEx
    lock_file.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD,
                         wintypes.DWORD, wintypes.DWORD, ctypes.POINTER(Overlapped)]
    lock_file.restype = wintypes.BOOL

    def claim(stream, shared, wait):
        flags = (0 if shared else 2) | (0 if wait else 1)
        if lock_file(msvcrt.get_osfhandle(stream.fileno()), flags, 0, 1, 0, ctypes.byref(Overlapped())):
            return True
        error = ctypes.get_last_error()
        if not wait and error == 33:  # ERROR_LOCK_VIOLATION
            return False
        raise ctypes.WinError(error)

else:
    import fcntl

    def claim(stream, shared, wait):
        flags = fcntl.LOCK_SH if shared else fcntl.LOCK_EX
        try:
            fcntl.flock(stream, flags if wait else flags | fcntl.LOCK_NB)
            return True
        except BlockingIOError:
            return False


def acquire(path, *, shared=False, wait=False):
    stream = path.open("a+b")
    try:
        if claim(stream, shared, wait):
            return stream
    except BaseException:
        stream.close()
        raise
    stream.close()
    return None


class TableLockedError(ValueError):
    pass


class TableLocks:
    def __init__(self, table, shared):
        self.directory = table.with_name(f".{table.name}.plypper-locks")
        self.directory.mkdir(exist_ok=True)
        self.open_lease = acquire(self.directory / "open", shared=shared)
        if self.open_lease is None:
            raise TableLockedError(f"DBF table is locked: {table}")
        self.file_lease = None
        self.record_leases = {}
        self.exclusive = not shared

    @contextmanager
    def serialize(self, name):
        with acquire(self.directory / name, wait=True):
            yield

    def lock_record(self, record, *, keep=False):
        if self.exclusive or self.file_lease is not None and not self.record_leases:
            return True
        with self.serialize("locks"):
            if not keep:
                self.unlock()
            if record in self.record_leases:
                return True
            if self.file_lease is None:
                self.file_lease = acquire(self.directory / "table", shared=True)
                if self.file_lease is None:
                    return False
            lease = acquire(self.directory / str(record))
            if lease is not None:
                self.record_leases[record] = lease
                return True
            if not self.record_leases:
                self.unlock()
            return False

    def lock_table(self):
        if self.exclusive or self.file_lease is not None and not self.record_leases:
            return True
        with self.serialize("locks"):
            self.unlock()
            self.file_lease = acquire(self.directory / "table")
            return self.file_lease is not None

    def can_write(self, record):
        return self.exclusive or (self.file_lease is not None
                                  and (not self.record_leases or record in self.record_leases))

    def unlock(self):
        for lease in self.record_leases.values():
            lease.close()
        self.record_leases.clear()
        if self.file_lease is not None:
            self.file_lease.close()
            self.file_lease = None

    def unlock_record(self, record):
        lease = self.record_leases.pop(record, None)
        if lease is not None:
            lease.close()
            if not self.record_leases:
                self.unlock()

    def close(self):
        self.unlock()
        self.open_lease.close()
