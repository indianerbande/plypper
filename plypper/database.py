"""DBF work areas with physical and indexed record navigation."""

from collections.abc import Callable
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass, replace
from functools import partial, wraps
from itertools import groupby
from operator import attrgetter
import os
from pathlib import PureWindowsPath
import struct

from .cdx import CdxKey, CdxTag, encode_cdx, read_cdx
from .dbf import FIELD_NAME, BlobTable, Table
from .dates import ClipperDate, EMPTY_DATE
from .dbf_text import export_line, import_record
from .locking import TableLockedError, TableLocks, acquire
from .mdx import MdxKey, MdxTag, encode_mdx, read_mdx
from .memo import FPT_TEXT, FptMemoFile, MdxMemoFile, MemoFile
from .ndx import NdxIndex, NdxKey, read_ndx
from .ntx import ConditionalIndex, Index, KeyExpression, fill_index, read_index
from .numeric import NUMERIC_TYPES
from .rdd_registry import RddRegistry
from .storage import FilePaths, atomic_write, data_path, journal_path, recover_table


INDEX_EXTENSIONS = {"DBFCDX": ".CDX", "DBFMDX": ".MDX", "DBFNDX": ".NDX", "DBFNTX": ".NTX"}
RDD_DRIVERS = INDEX_EXTENSIONS.keys() | {"DBF", "_DBFCDX", "DBFMEMO", "DBFBLOB"}
COMPOUND_DRIVERS = {"DBFCDX", "DBFMDX"}


EXTENDED_STRUCTURE = (
    ("FIELD_NAME", "C", 10, 0), ("FIELD_TYPE", "C", 1, 0),
    ("FIELD_LEN", "N", 3, 0), ("FIELD_DEC", "N", 3, 0),
)


@dataclass(frozen=True)
class Relation:
    child: int
    key: Callable
    text: str


@dataclass(frozen=True)
class OrderCondition:
    text: str = ""
    predicate: object = None
    all_records: bool = False
    stop: object = None
    progress: object = None
    every: int = 1
    start: int | None = None
    count: int | None = None
    record: int | None = None
    rest: bool = False
    descending: bool = False
    additive: bool = False
    current: bool = False

    @property
    def partial(self):
        return not self.all_records and (self.rest or self.current or self.stop is not None
                                         or any(value is not None for value in (self.start, self.count, self.record)))

    def records(self, area, table):
        if self.record is not None and not self.all_records:
            candidates = (self.record,)
        elif self.current:
            candidates = (area.record_number(position) for position in area.visible_positions())
        else:
            candidates = range(1, len(table.records) + 1)
        start = self.start
        if start is None and (self.rest or self.stop is not None or self.count is not None):
            start = area.recno()
        started = self.all_records or start is None or self.record is not None
        remaining = None if self.all_records else self.count
        predicate = area.compile_key("", self.stop) if self.stop is not None else None
        for number in candidates:
            if not started:
                started = number == start
            if not started or not 1 <= number <= len(table.records):
                continue
            if remaining is not None and remaining <= 0:
                return
            if predicate is not None and not predicate(table, table.records[number - 1], number):
                return
            yield number
            if remaining is not None:
                remaining -= 1


class TransferFileError(OSError):
    def __init__(self, path):
        super().__init__(str(path))
        self.path = path


def database_write(action):
    @wraps(action)
    def update(area, *args, **kwargs):
        with area.consistent_view():
            result = action(area, *args, **kwargs)
            if area.shared:
                try:
                    area.flush(preserve_buffer=True)
                except OSError:
                    area.reload_shared(force=True)
                    raise
            return result

    return update


class Database:
    def __init__(self, on_move=None, key_compiler=None, paths=None, *, file_handles=None):
        self.paths = paths if paths is not None else FilePaths()
        self.file_handles = file_handles
        self.table = None
        self.driver = "DBFNTX"
        self.requested_driver = self.driver
        self.memo_super = "DBFNTX"
        self.memo_extension = ""
        self.open_memo_extension = None
        self.indexes = []
        self.hidden_orders = set()
        self.pending_order_condition = OrderCondition()
        self.order = 0
        self.order_scopes = {}
        self.order_directions = {}
        self.keys_included = 0
        self.position = 0
        self.off_order_record = None
        self.default_unique = False
        self.memo_block = None
        self.bof_hit = False
        self.eof_override = None
        self.found = False
        self.hide_deleted = False
        self.filter = None
        self.filter_text = ""
        self.locator = None
        self.read_only = False
        self.shared = False
        self.locks = None
        self.blob_root_lease = None
        self.file_version = None
        self.refreshing = False
        self.move_pending = False
        self.dirty = False
        self.dirty_indexes = set()
        self.alias = ""
        self.open_name = ""
        self.buffer_valid = False
        self.record_updated = False
        self.on_move = on_move
        self.key_compiler = key_compiler
        self.key_record = None
        self.read_guard = nullcontext
        self.defer_flush = False

    def create(self, name, definitions, driver="DBFNTX"):
        with self.creating_table(name, definitions, driver):
            pass

    @contextmanager
    def creating_table(self, name, definitions, driver, *, protect_structural_index=False):
        driver, memo_extension = self.driver_configuration(driver)
        cdx, mdx = driver == "DBFCDX", driver == "DBFMDX"
        path = self.table_location(name, driver)
        if self.table is not None and self.table.path.resolve() == path.resolve():
            raise ValueError(f"DBF table is already open: {name}")
        lease = TableLocks(path, shared=False)
        try:
            recover_table(path)
            if (cdx or protect_structural_index) and data_path(path.with_suffix(".CDX"), "").exists():
                raise ValueError("Cannot recreate a DBF while its structural CDX exists")
            if mdx and data_path(path.with_suffix(".MDX"), "").exists():
                raise ValueError("Cannot recreate a DBF while its production MDX exists")
            table_type = BlobTable if driver == "DBFBLOB" else Table
            table = table_type.create(path, definitions, cdx=cdx, mdx=mdx, memo_block=self.memo_block,
                                      memo_extension=memo_extension)
            yield table
            table.write()
        finally:
            lease.close()

    def use(self, driver, name, alias, read_only, shared=False, *, source_name=None):
        requested = self.check_driver(driver)
        driver, memo_extension = self.driver_configuration(requested)
        self.close()
        path = self.table_location(name, driver, search=True)
        if not path.is_file():
            raise FileNotFoundError(f"DBF table not found: {path}")
        lease = TableLocks(path, shared)
        try:
            with lease.serialize("write"):
                table_type = BlobTable if driver == "DBFBLOB" else Table
                table = table_type.read(path, cdx=driver == "DBFCDX", mdx=driver == "DBFMDX",
                                        memo_extension=memo_extension)
                self.table, self.alias = table, alias
                self.driver = driver
                indexes = self.structural_indexes(table) if driver in COMPOUND_DRIVERS else []
                version = self.disk_version(path)
        except BaseException:
            self.table, self.alias = None, ""
            lease.close()
            raise
        self.table, self.locks, self.file_version = table, lease, version
        self.driver = driver
        self.replace_indexes(indexes)
        self.requested_driver, self.open_memo_extension = requested, memo_extension
        self.alias = alias
        self.open_name = os.fspath(name if source_name is None else source_name).replace("/", "\\")
        if not PureWindowsPath(self.open_name).suffix:
            self.open_name += path.suffix.upper()
        self.read_only = read_only
        self.shared = shared
        self.go_top()

    @staticmethod
    def check_driver(driver):
        if isinstance(driver, str) and driver.upper() in RDD_DRIVERS:
            name = driver.upper()
            return "DBFCDX" if name == "_DBFCDX" else name
        raise ValueError(f"Unsupported database driver: {driver}")

    def driver_configuration(self, driver):
        driver = self.check_driver(driver)
        if driver == "DBFMEMO":
            base = self.check_driver(self.memo_super)
            # The original MDX driver retains its own dBASE IV memo storage.
            return base, None if base == "DBFMDX" else (self.memo_extension or ".DBV")
        return driver, None

    def table_location(self, name, driver, *, search=False):
        extension = (self.memo_extension or ".DBV") if self.check_driver(driver) == "DBFBLOB" else ".DBF"
        return self.paths.location(name, extension, search=search)

    def structural_path(self, table):
        return data_path(table.path.with_suffix(self.index_extension()), "").resolve()

    def read_bag(self, path, table):
        reader = read_mdx if self.driver == "DBFMDX" else read_cdx
        return reader(path, table, self.compile_key)

    def structural_indexes(self, table):
        path = self.structural_path(table)
        if self.driver == "DBFMDX":
            return self.read_bag(path, table) if table.header[28] & 1 else []
        return self.read_bag(path, table) if path.is_file() else []

    def encode_bag(self, path, tags, table):
        if self.driver == "DBFMDX":
            return encode_mdx(table, tags, production=path == self.structural_path(table))
        return encode_cdx(tags)

    def index_writes(self, indexes, dirty=None):
        if self.driver in COMPOUND_DRIVERS:
            table = self.area()
            return [(path, self.encode_bag(path, list(tags), table))
                    for path, tags in groupby(indexes, key=attrgetter("path")) if dirty is None or path in dirty]
        return [(index.path, index.serialize()) for index in indexes
                if index.persistent and (dirty is None or index.path in dirty)]

    def area(self):
        if self.table is None:
            raise ValueError("No DBF table is open")
        return self.table

    def structure(self):
        if self.table is None:
            return []
        return [[field.name, field.kind, field.length, field.decimals] for field in self.table.fields]

    @property
    def index(self):
        return self.indexes[self.order - 1] if self.order else None

    def flush(self, *, force=False, preserve_buffer=False):
        if self.defer_flush and not force:
            return
        if self.dirty:
            related = self.index_writes(self.indexes, self.dirty_indexes)
            self.area().write(related)
            self.dirty = False
            self.dirty_indexes.clear()
            if self.shared:
                self.file_version = self.disk_version(self.table.path)
        if not preserve_buffer:
            self.record_updated = False

    def close(self, *, flush=True):
        if flush:
            self.flush()
        self.unlock_blob_root()
        if self.locks is not None:
            self.locks.close()
            self.locks = None
        self.table = None
        self.replace_indexes([])
        self.pending_order_condition = OrderCondition()
        self.order = 0
        self.order_scopes.clear()
        self.order_directions.clear()
        self.position = 0
        self.off_order_record = None
        self.bof_hit = False
        self.eof_override = None
        self.found = self.read_only = self.shared = self.dirty = False
        self.dirty_indexes.clear()
        self.alias = self.open_name = ""
        self.buffer_valid = self.record_updated = False
        self.filter = self.locator = None
        self.filter_text = ""
        self.read_guard = nullcontext
        self.defer_flush = False

    def writable_table(self, *, standalone=False):
        table = self.area()
        if self.driver == "DBFBLOB" and not standalone:
            raise ValueError("DBFBLOB has no DBF records")
        if self.read_only:
            raise ValueError("DBF updates require a writable work area")
        if self.key_record is not None:
            raise ValueError("A key expression cannot update its DBF table")
        return table

    @staticmethod
    def disk_version(path):
        stat = path.stat()
        return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns

    @contextmanager
    def consistent_view(self):
        if not self.shared or self.refreshing or self.key_record is not None:
            yield
            return
        with self.read_guard(), self.locks.serialize("write"):
            self.refreshing = True
            try:
                self.reload_shared()
                yield
            except BaseException:
                self.move_pending = False
                raise
            finally:
                self.refreshing = False
        if self.move_pending:
            self.move_pending = False
            self.notify_moved()

    def reload_shared(self, force=False):
        path = self.area().path
        if not force and not journal_path(path).exists() and self.file_version == self.disk_version(path):
            return
        cdx, mdx = self.driver == "DBFCDX", self.driver == "DBFMDX"
        table_type = BlobTable if self.driver == "DBFBLOB" else Table
        table = table_type.read(path, cdx=cdx, mdx=mdx, memo_extension=self.open_memo_extension)
        if cdx:
            paths = dict.fromkeys(index.path for index in self.indexes if index.path != self.structural_path(table))
            indexes = self.structural_indexes(table)
            for bag in paths:
                indexes.extend(self.read_bag(bag, table))
        elif mdx:
            paths = dict.fromkeys(index.path for index in self.indexes)
            indexes = [tag for bag in paths for tag in self.read_bag(bag, table)]
        else:
            indexes = [index.reload(table, self.compile_key) for index in self.indexes]
        recno = self.recno() if self.has_record() else None
        previous_tag = self.order_identity(self.index) if self.driver in COMPOUND_DRIVERS and self.index is not None else None
        self.table = table
        self.replace_indexes(indexes)
        if self.driver in COMPOUND_DRIVERS:
            self.order = next((order for order, tag in enumerate(indexes, 1)
                               if (tag.path, tag.name) == previous_tag), 0)
        self.position, self.off_order_record = self.record_position(recno)
        self.buffer_valid = not self.has_record()
        self.record_updated = False
        self.file_version = self.disk_version(path)
        self.dirty = False
        self.dirty_indexes.clear()

    def refresh(self):
        with self.consistent_view():
            pass

    def lock_record(self, record=None, *, keep=False):
        self.area()
        with self.consistent_view():
            if record is None:
                if not self.has_record():
                    if self.locks.record_leases and not keep:
                        self.unlock()
                    return True
                record = self.recno()
            elif not 1 <= int(record) <= self.lastrec():
                return False
            return self.locks.lock_record(record, keep=keep)

    def lock_table(self):
        self.area()
        with self.consistent_view():
            return self.locks.lock_table()

    def unlock(self):
        self.record_updated = False
        if self.locks is not None:
            self.locks.unlock()

    def unlock_record(self, record=None):
        if record is None:
            self.unlock()
        elif self.locks is not None and type(record) in NUMERIC_TYPES:
            self.locks.unlock_record(int(record))

    def record_locks(self):
        return list(self.locks.record_leases) if self.locks is not None else []

    def last_update(self):
        if self.table is None or self.driver == "DBFBLOB":
            return EMPTY_DATE
        self.refresh()
        year, month, day = self.table.header[1:4]
        # CA-Clipper 5.3 interprets the DBF header year relative to 1900.
        return ClipperDate.from_parts(1900 + year, month, day)

    def require_record_lock(self, record):
        if self.shared and not self.locks.can_write(record):
            raise ValueError(f"DBF record {record} must be locked before updating it")

    def lock_blob_root(self):
        if self.blob_root_lease is None:
            self.blob_root_lease = acquire(self.locks.directory / "blob-root")
        return self.blob_root_lease is not None

    def unlock_blob_root(self):
        if self.blob_root_lease is not None:
            self.blob_root_lease.close()
            self.blob_root_lease = None
        return True

    def blob_pointer(self, number):
        if not self.has_record():
            return 0
        field = self.area().field(number)
        return FptMemoFile.pointer(self.table.records[self.recno() - 1][field.span])

    @database_write
    def append_blob(self, kind, payload, *, root=False):
        memo = self.writable_table(standalone=True).memo
        if root and kind == FPT_TEXT and not payload:
            memo.set_root_pointer(0)
            pointer = 0
        else:
            pointer = memo.append_entry(kind, payload)
            if root:
                memo.set_root_pointer(pointer)
        self.dirty = True
        return pointer

    @database_write
    def append(self, unlock_all=True):
        table = self.writable_table()
        record = bytearray(b" " * table.record_size)
        position, off_order = self.insert_record(table, record, unlock_all)
        self.move_to(position, off_order=off_order)
        self.buffer_valid = self.record_updated = True

    @database_write
    def append_transfer_record(self, source, original, fields):
        table = self.writable_table()
        with table.memo.append_blocks() if table.memo is not None else nullcontext():
            record = table.transfer_record(source, original, fields)
            position, off_order = self.insert_record(table, record, unlock_all=True)
        self.move_to(position, off_order=off_order)
        self.buffer_valid = self.record_updated = True

    def insert_record(self, table, record, unlock_all):
        position = len(table.records)
        recno = position + 1
        keys = [index.record_key(table, record, recno) for index in self.indexes]
        if not self.locks.lock_record(recno, keep=not unlock_all):
            raise ValueError("Cannot lock the new DBF record")
        table.records.append(record)
        for index, key in zip(self.indexes, keys):
            key_position = self.insert_key(index, key, recno)
            if index is self.index:
                position = key_position
        self.dirty = True
        return (self.record_count(), recno) if position is None else (position, None)

    def field_get(self, number):
        if self.key_record is not None:
            table, record, _ = self.key_record
            field = table.field(number)
            return table.field_value(field, record[field.span])
        self.refresh()
        table = self.area()
        field = table.field(number)
        self.buffer_valid = True
        if not self.has_record():
            return table.field_value(field, b" " * field.length)
        return table.field_value(field, table.records[self.recno() - 1][field.span])

    @database_write
    def field_put(self, number, value):
        table = self.writable_table()
        field = table.field(number)
        if not self.has_record():
            raise ValueError("No current DBF record")
        recno = self.recno()
        self.require_record_lock(recno)
        record = table.records[recno - 1]
        previous = bytes(record[field.span])
        affected = [index for index in self.indexes if index.depends_on(field)]
        candidate = table
        if field.kind == "M" and affected:
            candidate = replace(table, memo=replace(table.memo, data=table.memo.data.copy()))
        raw = candidate.field_bytes(field, value, previous)
        updated = record.copy()
        updated[field.span] = raw
        self.replace_record(table, candidate, record, updated, recno, affected)
        return table.field_value(field, raw)

    def replace_record(self, table, candidate, record, updated, recno, affected):
        changes = []
        for index in affected:
            old_key = index.record_key(table, record, recno)
            new_key = index.record_key(candidate, updated, recno)
            if old_key != new_key:
                changes.append((index, old_key, new_key))
        record[:] = updated
        table.memo = candidate.memo
        for index, old_key, key in changes:
            old_position = index.find_entry(old_key, recno)
            if old_position is not None:
                index.entries.pop(old_position)
                self.dirty_indexes.add(index.path)
            new_position = self.insert_key(index, key, recno)
            if index is self.index:
                if new_position is None:
                    self.position, self.off_order_record = self.record_count(), recno
                else:
                    self.position, self.off_order_record = new_position, None
        self.dirty = True
        self.buffer_valid = self.record_updated = True
        self.notify_moved()

    def insert_key(self, index, key, recno):
        if key is None:
            return None
        item = (key, recno)
        position = index.insertion_position(key, recno)
        if index.unique and position < len(index.entries) and index.same_key(index.entries[position][0], key):
            return None
        index.entries.insert(position, item)
        self.dirty_indexes.add(index.path)
        return position

    @database_write
    def set_deleted(self, value):
        table = self.writable_table()
        if self.has_record():
            self.require_record_lock(self.recno())
            record = table.records[self.recno() - 1]
            marker = ord("*") if value else ord(" ")
            if record[0] != marker:
                indexes = self.indexes if self.driver in COMPOUND_DRIVERS else [
                    index for index in self.indexes if index.depends_on_deletion
                ]
                if indexes:
                    updated = record.copy()
                    updated[0] = marker
                    self.replace_record(table, table, record, updated, self.recno(), indexes)
                else:
                    record[0] = marker
                    self.dirty = True
                    self.buffer_valid = self.record_updated = True

    def delete(self):
        self.set_deleted(True)

    def recall(self):
        self.set_deleted(False)

    def pack(self):
        table = self.writable_table()
        self.replace_records(table, [record for record in table.records if record[0] != ord("*")], table.memo)

    def zap(self):
        table = self.writable_table()
        memo = None
        if table.memo is not None:
            if isinstance(table.memo, FptMemoFile):
                memo = table.memo.cleared()
            elif isinstance(table.memo, MdxMemoFile):
                memo = MdxMemoFile.create(table.path)
            else:
                memo = MemoFile.create(table.path, first_block=2)
        self.replace_records(table, [], memo)

    def reindex(self, progress=None, every=1):
        table = self.writable_table()
        self.replace_records(table, table.records, table.memo,
                             self.index_progress(progress, every, counted=self.driver == "DBFCDX"))

    def replace_records(self, table, records, memo, progress=None):
        if self.shared:
            raise ValueError("PACK, ZAP and REINDEX require exclusive DBF access")
        replacement = replace(table, header=table.header.copy(), records=records, memo=memo)
        indexes = [index.rebuild(replacement, progress) for index in self.indexes]
        replacement.write(self.index_writes(indexes))
        self.table = replacement
        self.replace_indexes(indexes)
        self.dirty = False
        self.dirty_indexes.clear()
        self.go_top()

    def deleted(self):
        if self.key_record is not None:
            return self.key_record[1][0] == ord("*")
        self.refresh()
        self.buffer_valid = True
        return self.has_record() and self.area().records[self.recno() - 1][0] == ord("*")

    def is_deleted(self, position):
        return self.area().records[self.record_number(position) - 1][0] == ord("*")

    def visible_positions(self, positions=None):
        if positions is None:
            positions = self.order_positions()
        for position in self.scoped_positions(self.index, positions):
            if self.hide_deleted and self.is_deleted(position):
                continue
            if self.filter is None or self.evaluate_at(position, self.filter):
                yield position

    def scoped_positions(self, index, positions):
        bounds = self.order_scopes.get(self.order_identity(index)) if index is not None else None
        if bounds is None:
            yield from positions
            return
        low, high = (None if bound is None else index.key.encode(bound[1]()) if callable(bound[1]) else bound[1]
                     for bound in bounds)
        for position in positions:
            key = index.entries[position][0]
            if ((low is None or key[:len(low)] >= low)
                    and (high is None or key[:len(high)] <= high)):
                yield position

    def evaluate_at(self, position, evaluator, *, off_order=None):
        saved = self.position, self.off_order_record, self.bof_hit, self.eof_override, self.found
        buffer = self.buffer_valid, self.record_updated
        self.position, self.off_order_record, self.bof_hit, self.eof_override = position, off_order, False, None
        try:
            return evaluator()
        finally:
            self.position, self.off_order_record, self.bof_hit, self.eof_override, self.found = saved
            self.buffer_valid, self.record_updated = buffer

    def set_filter(self, condition=None, text=""):
        self.area()
        self.filter = condition
        self.filter_text = text

    def locate(self, condition=None, stop=None, count=None, record=None, rest=False):
        self.locator = condition
        remaining = 1 if record is not None else None if count is None else int(count)
        if record is not None:
            self.go_to(record)
            positions = (self.position,) if not self.eof() and self.off_order_record is None else ()
        elif rest or stop is not None or count is not None:
            step = -1 if self.reversed_order() else 1
            positions = self.order_positions(after=self.position - step) if not self.eof() else ()
        else:
            positions = self.order_positions()
        self.find_record(positions, stop, remaining)

    def continue_locate(self):
        self.find_record(self.order_positions(after=self.position))

    def find_record(self, positions, stop=None, remaining=None):
        length = self.record_count()
        for position in self.visible_positions(positions):
            if stop is not None and not self.evaluate_at(position, stop):
                self.move_to(position)
                return
            if remaining is not None:
                if remaining <= 0:
                    self.move_to(position)
                    return
                remaining -= 1
            if self.locator is None or self.evaluate_at(position, self.locator):
                self.move_to(position)
                self.found = True
                return
        self.move_to(length)

    def evaluate_records(self, action, where=None, stop=None, count=None, record=None, rest=False):
        if record is not None:
            self.go_to(int(record))
            count = 1
        elif count is None and stop is None and not rest:
            self.go_top()
        remaining = None if count is None else int(count)
        while not self.eof() and (remaining is None or remaining > 0):
            if stop is not None and not stop():
                break
            if where is None or where():
                action()
            if remaining is not None:
                remaining -= 1
                if remaining == 0:
                    break
            self.skip()

    def tools_dbf_size(self):
        if self.table is None:
            return 0
        return len(self.table.header) + len(self.table.records) * self.table.record_size

    def tools_disk_size(self):
        if self.table is None:
            return 0
        with self.table.path.open("rb") as stream:
            header = stream.read(12)
        count, header_size, record_size = struct.unpack_from("<IHH", header, 4)
        return header_size + count * record_size

    def tools_field_info(self, position, attribute, default):
        if (self.table is None or type(position) not in NUMERIC_TYPES
                or not 1 <= int(position) <= len(self.table.fields)):
            return default
        return getattr(self.table.fields[int(position) - 1], attribute)

    def tools_field_number(self, name=None):
        return self.field_pos(name) if self.table is not None and isinstance(name, str) else 0

    def field_pos(self, name):
        table = self.key_record[0] if self.key_record is not None else self.area()
        return next((number for number, field in enumerate(table.fields, 1)
                     if field.name == name.upper()), 0)

    def compile_key(self, text, block=None):
        if self.key_compiler is None:
            raise ValueError(f"This NTX index requires a Clipper expression evaluator: {text}")
        action = self.key_compiler(text, block)

        def evaluate(table, record, recno):
            previous, self.key_record = self.key_record, (table, record, recno)
            try:
                return action()
            finally:
                self.key_record = previous

        return evaluate

    def index_progress(self, block, every, *, counted=False):
        if block is None:
            return None
        interval = max(1, int(every or 1))
        evaluate = self.compile_key("", block)
        if not counted:
            return lambda table, record, recno: recno % interval != 0 or evaluate(table, record, recno) is not False

        def track(table, record, recno, included):
            if included % interval and recno <= len(table.records):
                return True
            previous, self.keys_included = self.keys_included, included
            try:
                return evaluate(table, record, recno) is not False
            finally:
                self.keys_included = previous

        return track

    def create_index(self, name, expression, block=None, unique=None, descending=False, progress=None, every=1,
                     condition="", condition_block=None, *, order_condition=None):
        table = self.area()
        if self.driver in ("DBF", "DBFBLOB"):
            raise ValueError(f"{self.driver} does not support indexes")
        if self.read_only:
            raise ValueError("Cannot create an index in a read-only work area")
        if self.shared:
            raise ValueError("Creating an index requires exclusive DBF access")
        if self.driver in COMPOUND_DRIVERS:
            raise ValueError(f"Use INDEX ON ... TAG with {self.driver}")
        if self.driver == "DBFNDX" and descending:
            raise ValueError("DBFNDX does not create descending indexes")
        key_type, index_type = (NdxKey, NdxIndex) if self.driver == "DBFNDX" else (KeyExpression, Index)
        unique = self.default_unique if unique is None else bool(unique)
        key = key_type.bind(expression, table, lambda text: self.compile_key(text, block))
        path = self.paths.location(name, self.index_extension())
        if path == table.path.resolve() or (table.memo and path == table.memo.path.resolve()):
            raise ValueError(f"An {self.index_extension()[1:]} index cannot replace its DBF table or memo file")
        self.flush()
        state = order_condition or (OrderCondition(text=condition, predicate=condition_block) if condition else None)
        if state is not None and state.text:
            if self.driver != "DBFNTX":
                raise ValueError(f"{self.driver} does not support conditional single-order indexes")
            predicate = self.compile_key(state.text, state.predicate)
            index = ConditionalIndex(path, key, [], unique, descending, state.text, predicate, partial=state.partial)
        else:
            index = index_type(path, key, [], unique, descending, partial=bool(state and state.partial))
        fill_index(index, table, state.records(self, table) if state else None, self.index_progress(progress, every))
        index.write()
        indexes = [item for item in self.indexes if item.path != path] if state and state.additive else []
        self.replace_indexes([*indexes, index])
        self.order = len(self.indexes)
        self.go_top()

    def create_tag(self, name, expression, block=None, unique=None, descending=False, bag=None,
                   condition="", condition_block=None, progress=None, every=1, *, order_condition=None):
        if self.driver not in COMPOUND_DRIVERS:
            raise ValueError("INDEX ON ... TAG requires DBFCDX or DBFMDX")
        table = self.writable_table()
        if self.shared:
            raise ValueError(f"Creating a {self.index_extension()[1:]} tag requires exclusive DBF access")
        name = name.upper()
        if not FIELD_NAME.fullmatch(name):
            raise ValueError(f"Invalid {self.index_extension()[1:]} tag name: {name}")
        key_type, tag_type = (MdxKey, MdxTag) if self.driver == "DBFMDX" else (CdxKey, CdxTag)
        key = key_type.bind(expression, table, lambda text: self.compile_key(text, block))
        extension = self.index_extension()
        path = self.structural_path(table) if not bag else self.paths.location(bag, extension, search=True)
        if path.suffix.upper() != extension:
            raise ValueError(f"A {extension[1:]} tag file must have the {extension} extension")
        unique = self.default_unique if unique is None else bool(unique)
        predicate = self.compile_key(condition, condition_block) if condition else None
        tag = tag_type(path, key, [], unique, descending, name, condition, predicate)
        callback = self.index_progress(progress, every, counted=self.driver == "DBFCDX")
        if self.driver == "DBFCDX":
            tag = tag.rebuild(table, callback, record_numbers=order_condition.records(self, table)
                              if order_condition is not None else None)
        else:
            tag = tag.rebuild(table, callback)
        self.flush()
        attached = [item for item in self.indexes if item.path == path]
        existing = attached or (self.read_bag(path, table) if path.is_file() else [])
        updated = [item for item in existing if item.name != name] + [tag]
        first = next((number for number, item in enumerate(self.indexes) if item.path == path), len(self.indexes))
        if path == self.structural_path(table):
            first = 0
        indexes = [item for item in self.indexes if item.path != path]
        indexes[first:first] = updated
        self.write_bag(path, updated, table)
        self.replace_indexes(indexes)
        self.order = first + len(updated)
        self.hidden_orders.discard(self.order_identity(tag))
        self.go_top()

    def write_bag(self, path, tags, table):
        data = self.encode_bag(path, tags, table)
        if self.driver == "DBFMDX" and path == self.structural_path(table):
            replacement = replace(table, header=table.header.copy())
            replacement.header[28] |= 1
            replacement.write([(path, data)])
            table.header[:] = replacement.header
        else:
            atomic_write(path, data)

    def replace_indexes(self, indexes):
        if self.file_handles is not None:
            self.file_handles.release_indexes(self, {index.path for index in indexes})
        self.indexes = indexes
        self.hidden_orders.intersection_update(self.order_identity(index) for index in indexes)

    def selectable_indexes(self):
        return [(number, index) for number, index in enumerate(self.indexes, 1)
                if self.order_identity(index) not in self.hidden_orders]

    def take_order_condition(self):
        state, self.pending_order_condition = self.pending_order_condition, OrderCondition()
        return state

    @staticmethod
    def last_order_value(index):
        if index is not None and index.entries:
            key, _ = max(index.entries, key=lambda entry: entry[1])
            return index.key.decode(key)
        return None

    def create_order(self, bag, tag, expression, block, unique):
        state = self.take_order_condition()
        if self.driver in COMPOUND_DRIVERS:
            self.create_tag(tag, expression, block, unique, state.descending, bag, state.text,
                            state.predicate, state.progress, state.every, order_condition=state)
        else:
            self.create_index(bag or tag, expression, block, unique, state.descending,
                              state.progress, state.every, order_condition=state)
        return self.last_order_value(self.index)

    def index_extension(self):
        return INDEX_EXTENSIONS.get(self.driver, "")

    def read_single_index(self, path, table):
        reader = read_ndx if self.driver == "DBFNDX" else read_index
        return reader(path, table, self.compile_key)

    def set_index(self, name):
        if self.driver == "DBFMDX":
            return self.add_indexes(name)
        if self.driver == "DBFCDX":
            return self.set_indexes(name)
        with self.consistent_view():
            table = self.area()
            path = self.paths.location(name, self.index_extension(), search=True)
            if any(index.path == path for index in self.indexes):
                return
            self.flush()
            self.indexes.append(self.read_single_index(path, table))
            if len(self.indexes) == 1:
                self.order = 1
                self.go_top()

    def set_indexes(self, *names):
        if self.driver == "DBFMDX":
            with self.consistent_view():
                table = self.area()
                self.flush()
                paths = list(dict.fromkeys(self.paths.location(name, ".MDX", search=True) for name in names))
                indexes = [tag for path in paths for tag in self.read_bag(path, table)]
                record = self.recno()
                self.replace_indexes(indexes)
                self.order = 0
                self.go_to(record)
            return
        if self.driver == "DBFCDX":
            with self.consistent_view():
                table = self.area()
                self.flush()
                structural = self.structural_path(table)
                indexes = self.structural_indexes(table)
                paths = [self.paths.location(name, ".CDX", search=True) for name in names]
                if len(set(paths)) != len(paths) or any(path.suffix.upper() != ".CDX" for path in paths):
                    raise ValueError("Invalid or duplicate CDX filename in SET INDEX TO")
                order = 0
                for path in paths:
                    if path == structural:
                        if indexes and not order:
                            order = 1
                        continue
                    bag = read_cdx(path, table, self.compile_key)
                    if bag and not order:
                        order = len(indexes) + 1
                    indexes.extend(bag)
                record = self.recno()
                self.replace_indexes(indexes)
                self.hidden_orders.clear()
                self.order = order
                self.go_to(record)
            return
        with self.consistent_view():
            table = self.area()
            self.flush()
            paths = [self.paths.location(name, self.index_extension(), search=True) for name in names]
            if len(set(paths)) != len(paths):
                raise ValueError(f"Duplicate {self.index_extension()[1:]} file in SET INDEX TO")
            self.replace_indexes([self.read_single_index(path, table) for path in paths])
            self.order = 1 if self.indexes else 0
            self.go_top()

    def add_order_bag(self, name, tag=None):
        if self.driver not in COMPOUND_DRIVERS:
            self.set_index(name)
            path = self.paths.location(name, self.index_extension(), search=True)
            return next((index for index in self.indexes if index.path == path), None)
        with self.consistent_view():
            path = self.paths.location(name, self.index_extension(), search=True)
            self.flush()
            attached = [index for index in self.indexes if index.path == path]
            bag = attached or self.read_bag(path, self.area())
            selected = [index for index in bag if not isinstance(tag, str) or index.name == tag.upper()]
            if path == self.structural_path(self.area()) and attached:
                selected = attached
            if not selected:
                return None
            if not attached:
                self.replace_indexes([*self.indexes, *bag])
                self.hidden_orders.update(self.order_identity(index) for index in bag if index not in selected)
            self.hidden_orders.difference_update(self.order_identity(index) for index in selected)
            if not self.order:
                self.order = self.indexes.index(selected[0]) + 1
            self.go_top()
        return None

    def add_indexes(self, *names):
        if self.driver == "DBFMDX":
            attached = list(dict.fromkeys(str(tag.path) for tag in self.indexes))
            order = self.order
            self.set_indexes(*attached, *names)
            self.set_order(order)
            return
        if self.driver != "DBFCDX":
            for name in names:
                self.set_index(name)
            return
        paths = {tag.path for tag in self.indexes}
        paths -= {self.structural_path(self.area())}
        existing = list(dict.fromkeys(str(tag.path) for tag in self.indexes if tag.path in paths))
        new = [str(self.paths.location(name, ".CDX", search=True)) for name in names]
        active = self.order_identity(self.index) if self.index else None
        self.set_indexes(*dict.fromkeys(existing + new))
        if active is not None:
            self.focus_order(next(i for i, index in enumerate(self.indexes, 1) if self.order_identity(index) == active))

    def set_order(self, order, bag=None):
        self.refresh()
        orders = self.selectable_indexes()
        if bag is not None:
            path = self.paths.location(bag, self.index_extension(), search=True)
            orders = [(number, index) for number, index in orders if index.path == path]
        if isinstance(order, str) and self.driver in COMPOUND_DRIVERS:
            focus = next((number for number, tag in orders if tag.name == order.upper()), 0)
        elif type(order) is int and 0 <= order <= len(orders):
            focus = orders[order - 1][0] if order else 0
        elif bag is not None and type(order) is int:
            focus = 0
        else:
            raise ValueError(f"Invalid index order: {order}")
        self.focus_order(focus)

    def focus_order(self, number):
        recno = self.recno()
        self.order = number
        self.go_to(recno)

    @staticmethod
    def order_identity(index):
        return index.path, getattr(index, "name", None)

    def reversed_order(self):
        index = self.index
        if index is None:
            return False
        return self.order_directions.get(self.order_identity(index), index.descending) != index.descending

    def order_positions(self, *, backwards=False, after=None):
        length = self.record_count()
        if after == length and not backwards:
            return ()
        if self.reversed_order() != backwards:
            return range(length - 1 if after is None else after - 1, -1, -1)
        return range(0 if after is None else after + 1, length)

    def index_positions(self, index, *, visible):
        if index is self.index:
            positions = self.order_positions()
        else:
            positions = range(len(index.entries))
            if self.index_descending(index) != index.descending:
                positions = reversed(positions)
        scoped = self.scoped_positions(index, positions)
        # CDX order information evaluates the filter while counting even
        # records hidden from ordinary navigation by SET DELETED.
        if not visible or self.filter is None:
            return scoped
        if index is self.index:
            return (position for position in scoped if self.evaluate_at(position, self.filter))
        return (position for position in scoped if self.index_filter_matches(index.entries[position][1]))

    def index_filter_matches(self, recno):
        position, off_order = self.record_position(recno)
        return self.evaluate_at(position, self.filter, off_order=off_order)

    def skip_unique(self, *, backwards=False):
        index = self.index
        if index is None:
            self.skip(-1 if backwards else 1)
            return True
        start = self.position
        length = self.record_count()
        previous = index.entries[start][0] if start < length and self.off_order_record is None else None
        if backwards and start == length and self.reversed_order():
            start = -1
        positions = self.order_positions(backwards=backwards, after=start)
        target = next((position for position in self.visible_positions(positions)
                       if index.entries[position][0] != previous), None)
        if target is not None:
            self.move_to(target)
        elif backwards:
            first = next(self.visible_positions(), length)
            self.move_to(first, bof=True, eof=False if length else None)
        else:
            self.move_to(length)
        return True

    def order_scope(self, side, *args):
        return self.index_scope(self.index, side, *args)

    def index_scope(self, index, side, *args):
        if self.driver == "DBFMDX":
            return args[0] if args else None
        if index is None or self.driver != "DBFCDX":
            return None
        if side not in (0, 1):
            raise ValueError("ORDSCOPE requires 0 for top or 1 for bottom")
        identity = self.order_identity(index)
        descending = self.order_directions.get(identity, index.descending)
        slot = 1 - int(side) if descending else int(side)
        bounds = self.order_scopes.setdefault(identity, [None, None])
        previous = bounds[slot]
        if args:
            value = args[0]
            bounds[slot] = None if value is None else (value, index.key.encode(value))
        return previous[0] if previous is not None else None

    def index_descending(self, index, descending=None):
        if index is None:
            return False
        identity = self.order_identity(index)
        previous = self.order_directions.get(identity, index.descending)
        if type(descending) is bool:
            self.order_directions[identity] = descending
        return previous

    @database_write
    def custom_tag(self, index, value):
        previous = index.custom
        if type(value) is bool and value != previous:
            self.writable_table()
            index.custom = value
            self.dirty = True
            self.dirty_indexes.add(index.path)
        return previous

    @database_write
    def change_custom_key(self, index, *, adding):
        if not index.custom:
            raise ValueError("Adding or deleting CDX keys requires a custom order")
        if not self.has_record():
            return False
        table = self.writable_table()
        recno = self.recno()
        self.require_record_lock(recno)
        # The DOS driver computes the key from the record even when
        # DBORDERINFO supplied a fourth argument.
        key = index.key.for_record(table, table.records[recno - 1], recno)
        position = index.find_entry(key, recno)
        if adding:
            if self.insert_key(index, key, recno) is None:
                return False
        else:
            if position is None:
                return False
            index.entries.pop(position)
            self.dirty_indexes.add(index.path)
        self.dirty = True
        self.position, self.off_order_record = self.record_position(recno)
        return True

    def destroy_order(self, name, bag=None):
        if self.driver not in COMPOUND_DRIVERS:
            return None
        if self.shared:
            raise ValueError(f"Deleting a {self.index_extension()[1:]} tag requires exclusive DBF access")
        table = self.writable_table()
        path = self.paths.location(bag, self.index_extension(), search=True) if bag else None
        identity = next((self.order_identity(tag) for tag in self.indexes
                         if tag.name == name.upper() and (path is None or path == tag.path)), None)
        if identity is None:
            return None
        path, _ = identity
        record = self.recno()
        active = self.order_identity(self.index) if self.index else None
        self.flush()
        remaining = [tag for tag in self.indexes if self.order_identity(tag) != identity]
        tags = [tag for tag in remaining if tag.path == path]
        if tags or self.driver == "DBFMDX":
            self.write_bag(path, tags, table)
        else:
            path.unlink()
        self.replace_indexes(remaining)
        self.order = next((i for i, tag in enumerate(remaining, 1) if self.order_identity(tag) == active), 0)
        self.order_scopes.pop(identity, None)
        self.order_directions.pop(identity, None)
        self.go_to(record)

    def index_ord(self):
        if self.driver == "DBFMDX":
            return 0
        return next((position for position, (slot, _) in enumerate(self.selectable_indexes(), 1)
                     if slot == self.order), 0)

    def driver_name(self):
        if self.table is None:
            return ""
        return "_DBFCDX" if self.driver == "DBFCDX" else self.driver

    def index_key(self, order=None):
        order = self.order if order is None else order
        if self.driver == "DBFMDX":
            return self.indexes[order].key.text if 0 <= order < len(self.indexes) else ""
        return self.indexes[order - 1].key.text if 1 <= order <= len(self.indexes) else ""

    def seek(self, key, soft, last=False):
        self.refresh()
        if self.index is None:
            raise ValueError("SEEK requires an active index")
        query = self.index.key.encode(key)
        entries = self.index.entries
        if self.reversed_order():
            positions = (position for position in self.order_positions()
                         if (entries[position][0][:len(query)] >= query if self.index.descending
                             else entries[position][0][:len(query)] <= query))
        else:
            start = self.index.lower_bound(query)
            positions = range(start, len(entries))
        candidates = self.visible_positions(positions)
        position = next(candidates, len(entries))

        def exact(index):
            return self.index.seek_match(entries[index][0], query)

        found = position < len(entries) and exact(position)
        if last and found and self.driver == "DBFCDX":
            for candidate in candidates:
                if not exact(candidate):
                    break
                position = candidate
        self.move_to(position)
        self.found = found
        if not self.found and not soft:
            self.move_to(len(entries))
        return self.found

    def move_to(self, position, *, bof=False, eof=None, off_order=None):
        self.position, self.bof_hit, self.eof_override = position, bof, eof
        self.off_order_record = off_order
        self.found = False
        self.buffer_valid = not self.has_record()
        self.record_updated = False
        self.notify_moved()

    def notify_moved(self):
        if self.refreshing:
            self.move_pending = True
        elif self.on_move is not None:
            self.on_move()

    def go_top(self):
        self.refresh()
        self.go_end(self.order_positions())

    def go_bottom(self):
        self.refresh()
        self.go_end(self.order_positions(backwards=True))

    def go_end(self, positions):
        count = self.record_count()
        target = next(self.visible_positions(positions), count)
        self.move_to(target, bof=target == count)

    def go_to(self, record):
        self.refresh()
        record = int(record)
        position, off_order = self.record_position(record)
        self.move_to(position, bof=not 1 <= record <= self.lastrec(), off_order=off_order)

    def record_position(self, record):
        count = self.record_count()
        if record is None or not 1 <= record <= self.lastrec():
            return count, None
        if self.index is None:
            return record - 1, None
        position = next((i for i, (_, number) in enumerate(self.index.entries) if number == record), None)
        return (count, record) if position is None else (position, None)

    def clear_index(self):
        record = self.recno()
        self.flush()
        if self.driver == "DBFCDX":
            structural = self.structural_path(self.area())
            self.replace_indexes([tag for tag in self.indexes if tag.path == structural])
        else:
            self.replace_indexes([])
        self.order = 0
        self.go_to(record)

    def skip(self, count=1):
        self.refresh()
        count = int(count)
        if not count:
            self.move_to(self.position, off_order=self.off_order_record)
            return
        length = self.record_count()
        backwards = count < 0
        after = self.position
        if backwards and self.position == length and self.reversed_order():
            after = -1
        positions = self.order_positions(backwards=backwards, after=after) if self.off_order_record is None else ()
        for number, position in enumerate(self.visible_positions(positions), 1):
            if number == abs(count):
                self.move_to(position)
                return
        if not backwards:
            self.move_to(length)
        else:
            first = next(self.visible_positions(), length)
            self.move_to(first, bof=True, eof=False if length else None)

    def found_key(self):
        self.area()
        return self.found

    def eof(self):
        self.refresh()
        return not self.has_record() if self.eof_override is None else self.eof_override

    def bof(self):
        self.area()
        return self.bof_hit

    def recno(self):
        if self.key_record is not None:
            return self.key_record[2]
        if self.off_order_record is not None:
            return self.off_order_record
        return self.record_number(self.position)

    def record_number(self, position):
        if self.index is not None:
            return self.index.entries[position][1] if position < len(self.index.entries) else self.lastrec() + 1
        return position + 1

    def has_record(self):
        return self.off_order_record is not None or self.position < self.record_count()

    def record_count(self):
        return len(self.index.entries) if self.index is not None else self.lastrec()

    def lastrec(self):
        return len(self.area().records)


class WorkAreas:
    def __init__(self, key_compiler=None, *, linked_drivers=(), default_rdd_startup=True, file_handles=None):
        self.paths = FilePaths()
        self.selected = 1
        self.areas = {}
        self.field_symbols = set()
        self.softseek = False
        self.hide_deleted = False
        self.relations = {}
        self.key_compiler = key_compiler
        self.file_handles = file_handles
        self.exclusive = True
        self.unique = False
        self.default_driver = "DBFNTX" if default_rdd_startup else ""
        self.rdd_registry = RddRegistry(linked_drivers, has_default=default_rdd_startup)
        self.memo_block_size = None
        self.memo_super = "DBFNTX"
        self.memo_extension = ""

    @property
    def current(self):
        if self.selected not in self.areas:
            number = self.selected
            self.areas[number] = Database(
                lambda: self.refresh_relations(number),
                partial(self.key_compiler, number) if self.key_compiler is not None else None,
                self.paths, file_handles=self.file_handles,
            )
            self.areas[self.selected].hide_deleted = self.hide_deleted
            self.areas[self.selected].default_unique = self.unique
            self.areas[self.selected].memo_block = self.memo_block_size
            self.areas[self.selected].memo_super = self.memo_super
            self.areas[self.selected].memo_extension = self.memo_extension
        return self.areas[self.selected]

    def next_free(self):
        for number in range(1, 251):
            if number not in self.areas or self.areas[number].table is None:
                return number
        raise ValueError("No free DBF work area")

    def select(self, alias=None):
        if alias is None:
            return self.selected
        return next((number for number, area in self.areas.items() if area.alias == alias.upper()
                     and area.table is not None), 0)

    def select_area(self, area):
        if isinstance(area, str):
            if area.isascii() and area.isdecimal():
                area = int(area)
            else:
                number = self.select(area)
                if not number:
                    raise ValueError(f"Unknown DBF alias: {area}")
                area = number
        if type(area) is not int or not 0 <= area <= 250:
            raise ValueError(f"Invalid DBF work area: {area}")
        self.selected = area or self.next_free()

    def alias(self, number=None):
        area = self.current if number is None or number == 0 else self.areas.get(number)
        return area.alias if area is not None else ""

    def create(self, name, definitions, driver=None):
        driver = driver or self.default_driver
        path = self.current.table_location(name, driver)
        if self.table_is_open(path):
            raise ValueError(f"DBF table is already open: {name}")
        self.current.create(path, definitions, driver)
        self.field_symbols.update(definition[0].strip().upper() for definition in definitions)
        self.rdd_registry.activate(driver)

    def create_from_structure(self, name, source=None, driver=None, new=False, alias=None):
        driver = self.default_driver if driver is None else Database.check_driver(driver)
        if source is None:
            definitions = EXTENDED_STRUCTURE
        else:
            with self.transfer_source(source, driver) as area:
                table = area.area()
                fields = [table.field(area.field_pos(field))
                          for field in ("FIELD_NAME", "FIELD_TYPE", "FIELD_LEN", "FIELD_DEC")]
                definitions = []
                for record in table.records:
                    if record[0] == ord("*"):
                        continue
                    field, kind, length, decimals = [table.field_value(col, record[col.span]) for col in fields]
                    definitions.append((field.strip(), kind.strip(), int(length), int(decimals)))
        self.create(name, definitions, driver)
        self.use(new, driver, name, alias)

    def sort_to(self, name, fields, where=None, stop=None, count=None, record=None, rest=False):
        source = self.current
        path = self.paths.location(name, ".DBF")
        if self.table_is_open(path):
            raise TransferFileError(path)
        records = []

        def record_at_position():
            row = table.records[source.recno() - 1]
            key = []
            for column, flags in columns:
                value = table.field_value(column, row[column.span])
                if column.kind == "C":
                    value = row[column.span] if "C" not in flags else value.upper().encode("cp437", "replace")
                elif column.kind == "D":
                    value = value.julian
                key.append(value)
            records.append((key, row.copy()))

        with source.consistent_view():
            table = source.area()
            columns = [(table.field(position), flags) for field, flags in fields if (position := source.field_pos(field))]
            if not fields or any(column.kind == "M" for column, _ in columns):
                raise ValueError("SORT ON requires non-memo field names")
            definitions = source.structure()
            source.evaluate_records(record_at_position, where, stop, count, record, rest)
        for index in reversed(range(len(columns))):
            records.sort(key=lambda item: item[0][index], reverse="D" in columns[index][1])
        with source.creating_table(path, definitions, source.driver, protect_structural_index=True) as target:
            pairs = target.transfer_fields(table)
            logical_fields = [field for field in target.fields if field.kind == "L"]
            for _, row in records:
                record = target.transfer_record(table, row, pairs)
                record[0] = ord(" ")
                for field in logical_fields:
                    record[field.span] = field.encode(field.decode(record[field.span]))
                target.records.append(record)

    def table_is_open(self, path):
        return any(area.table is not None and area.table.path.resolve() == path for area in self.areas.values())

    @staticmethod
    def selected_structure(area, fields):
        area.area()
        definitions = area.structure()
        if not fields:
            return definitions
        by_name = {definition[0]: definition for definition in definitions}
        names = [field.upper() for field in fields]
        return [by_name[field] for field in names if field in by_name]

    def copy_structure(self, name, fields):
        source = self.current
        self.create(name, self.selected_structure(source, fields), self.transfer_driver())

    def copy_structure_extended(self, name):
        source = self.current
        path = self.paths.location(name, ".DBF")
        if self.table_is_open(path):
            raise TransferFileError(path)
        with source.creating_table(path, EXTENDED_STRUCTURE, source.driver, protect_structural_index=True) as target:
            for definition in source.structure():
                row = bytearray(b" " * target.record_size)
                for field, value in zip(target.fields, definition):
                    row[field.span] = field.encode(value)
                target.records.append(row)

    def total_to(self, name, key, fields, where, stop, count, record, rest):
        source = self.current
        path = self.paths.location(name, ".DBF")
        if self.table_is_open(path):
            raise TransferFileError(path)
        definitions = [definition for definition in source.structure() if definition[1] != "M"]
        with source.creating_table(path, definitions, source.driver, protect_structural_index=True) as target:
            table = source.area()
            pairs = target.transfer_fields(table)
            sums = [(source_field, target_field) for source_field, target_field in pairs
                    if source_field.kind == "N" and source_field.name in fields]
            previous = object()

            def accumulate():
                nonlocal previous
                value = key()
                row = source.area().records[source.recno() - 1]
                if (type(value) is bool) != (type(previous) is bool) or value != previous:
                    target.records.append(target.transfer_record(source.area(), row, pairs))
                else:
                    result = target.records[-1]
                    for source_field, target_field in sums:
                        current = target_field.decode(result[target_field.span])
                        result[target_field.span] = target_field.encode(current + source_field.decode(row[source_field.span]))
                previous = value

            source.evaluate_records(accumulate, where, stop, count, record, rest)

    def join_to(self, alias, name, fields, condition):
        source = self.current
        other = self.areas[self.area_number(alias)]
        path = self.paths.location(name, ".DBF")
        if self.table_is_open(path):
            raise TransferFileError(path)
        if source is other:
            raise ValueError("JOIN requires two work areas")
        if not fields:
            primary = {field.name for field in source.area().fields}
            fields = [(None, field.name) for field in source.area().fields]
            fields.extend((alias, field.name) for field in other.area().fields if field.name not in primary)
        columns = []
        for field_alias, field_name in fields:
            area = self.field_area(field_alias)
            field_number = area.field_pos(field_name)
            if field_alias is None and not field_number:
                area, field_number = other, other.field_pos(field_name)
            columns.append((area, area.area().field(field_number)))
        definitions = [(field.name, field.kind, field.length, field.decimals) for _, field in columns]
        with source.creating_table(path, definitions, source.driver, protect_structural_index=True) as target:
            def append_match():
                if condition is None or condition():
                    row = bytearray(b" " * target.record_size)
                    for target_field, (area, source_field) in zip(target.fields, columns):
                        table = area.area()
                        value = table.records[area.recno() - 1][source_field.span]
                        if source_field.kind == "M":
                            value = target.field_bytes(target_field, table.field_value(source_field, value), row[target_field.span])
                        row[target_field.span] = value
                    target.records.append(row)

            source.evaluate_records(lambda: other.evaluate_records(append_match))

    def copy_to(self, name, fields, driver, where, stop, count, record, rest):
        source = self.current
        path = self.paths.location(name, ".DBF")
        if self.table_is_open(path):
            raise TransferFileError(path)
        definitions = self.selected_structure(source, fields)
        try:
            with source.creating_table(path, definitions, driver, protect_structural_index=True) as target:
                pairs = target.transfer_fields(source.area())

                def copy_record():
                    table = source.area()
                    row = table.records[source.recno() - 1]
                    target.records.append(target.transfer_record(table, row, pairs))

                source.evaluate_records(copy_record, where, stop, count, record, rest)
        except (OSError, TableLockedError) as error:
            raise TransferFileError(path) from error

    def copy_to_text(self, name, fields, format_name, quote, where, stop, count, record, rest):
        source = self.current
        path = self.paths.location(name, ".TXT")
        if self.table_is_open(path):
            raise TransferFileError(path)
        output = bytearray()
        with source.consistent_view():
            table = source.area()
            definitions = self.selected_structure(source, fields)
            columns = [table.field(source.field_pos(field)) for field, kind, _, _ in definitions if kind != "M"]

            def copy_record():
                output.extend(export_line(table, table.records[source.recno() - 1], columns, format_name, quote))

            source.evaluate_records(copy_record, where, stop, count, record, rest)
        try:
            atomic_write(path, output + b"\x1a")
        except OSError as error:
            raise TransferFileError(path) from error

    @contextmanager
    def text_transfer_source(self, name, fields, format_name, quote):
        path = self.paths.location(name, ".TXT", search=True)
        definitions = [definition for definition in self.selected_structure(self.current, fields) if definition[1] != "M"]
        try:
            lines = path.read_bytes().partition(b"\x1a")[0].splitlines()
        except OSError as error:
            raise TransferFileError(path) from error
        table = Table.create(path, definitions)
        table.records.extend(import_record(table, line, format_name, quote) for line in lines)
        previous = self.selected
        self.select_area(0)
        number = self.selected
        source = self.current
        source.table = table
        source.alias = path.stem.upper()
        try:
            source.go_top()
            yield source
        finally:
            self.selected = number
            try:
                self.close_area()
            finally:
                self.selected = previous

    @contextmanager
    def transfer_source(self, name, driver):
        path = self.paths.location(name, ".DBF", search=True)
        previous = self.selected
        self.select_area(0)
        number = self.selected
        source = self.current
        try:
            try:
                source.use(driver, path, path.stem.upper(), read_only=True, shared=True)
            except (OSError, TableLockedError) as error:
                raise TransferFileError(path) from error
            yield source
        finally:
            self.selected = number
            try:
                self.close_area()
            finally:
                self.selected = previous

    def index_extension(self):
        area = self.current
        if area.table is not None:
            return area.index_extension()
        if not self.default_driver:
            return ""
        driver, _ = area.driver_configuration(self.default_driver)
        return INDEX_EXTENSIONS.get(driver, "")

    def transfer_driver(self, driver=None):
        area = self.current
        if driver is None:
            driver = (self.default_driver if "DBFMEMO" in (self.default_driver, area.requested_driver)
                      else area.driver)
        return Database.check_driver(driver)

    def set_default_driver(self, driver=None):
        previous = self.default_driver
        if driver is not None:
            Database.check_driver(driver)
            self.default_driver = driver.upper()
            self.rdd_registry.activate(driver)
        return previous

    def list_drivers(self, kind=None):
        return self.rdd_registry.listing(kind)

    def register_driver(self, name=None, kind=None):
        self.rdd_registry.register(name, kind)

    def set_memo_super(self, driver=None):
        previous = self.memo_super
        if isinstance(driver, str) and driver.upper() in RDD_DRIVERS - {"DBFMEMO", "DBFCDX", "DBFBLOB"}:
            self.memo_super = driver.upper()
            for area in self.areas.values():
                area.memo_super = self.memo_super
        return previous

    def set_memo_extension(self, extension=None):
        previous = self.memo_extension
        if isinstance(extension, str):
            self.memo_extension = extension
            for area in self.areas.values():
                area.memo_extension = extension
        return previous

    def area_number(self, selector):
        if isinstance(selector, str):
            if selector.upper() in ("FIELD", "_FIELD"):
                return self.selected
            selector = self.select(selector)
        if type(selector) is not int or selector not in self.areas or self.areas[selector].table is None:
            raise ValueError("No matching open DBF work area")
        return selector

    def set_exclusive(self, exclusive):
        self.exclusive = exclusive

    def set_unique(self, unique):
        self.unique = unique
        for area in self.areas.values():
            area.default_unique = unique

    def set_memo_block(self, size):
        if type(size) not in NUMERIC_TYPES or not 8 <= int(size) <= 65535:
            raise ValueError("Invalid FPT memo block size")
        self.memo_block_size = int(size)
        for area in self.areas.values():
            area.memo_block = self.memo_block_size

    def use(self, new_area=False, driver=None, name=None, alias=None, shared=None, read_only=False):
        shared = not self.exclusive if shared is None else shared
        if new_area:
            self.select_area(0)
        if not name:
            self.close_area()
            return
        driver = driver or self.default_driver
        path = self.current.table_location(name, driver, search=True)
        alias = (alias or path.stem).upper()
        for number, area in self.areas.items():
            if number != self.selected and area.table is not None:
                if area.alias == alias or (area.table.path.resolve() == path and not (shared and area.shared)):
                    raise ValueError(f"DBF table or alias is already open: {alias}")
        self.close_area()
        area = self.current
        area.use(driver, path, alias, read_only, shared, source_name=name)
        self.field_symbols.update(field.name for field in area.table.fields)
        self.rdd_registry.activate(driver)

    def close_area(self):
        self.current.close()
        self.clear_relations()
        for parent, children in tuple(self.relations.items()):
            self.relations[parent] = [relation for relation in children if relation.child != self.selected]

    def close_alias(self, alias):
        previous = self.selected
        self.selected = self.area_number(alias)
        try:
            self.close_area()
        finally:
            self.selected = previous

    def close_all(self, *, flush=True):
        for area in self.areas.values():
            area.close(flush=flush)
        self.selected = 1
        self.relations.clear()

    def commit_all(self):
        for area in self.areas.values():
            area.flush()

    def unlock_all(self):
        for area in self.areas.values():
            area.unlock()

    def field_area(self, alias):
        if alias in (None, "FIELD", "_FIELD"):
            return self.current
        return self.areas[self.area_number(alias)]

    def field_get(self, alias, name):
        area = self.field_area(alias)
        return area.field_get(area.field_pos(name))

    def field_put(self, alias, name, value):
        area = self.field_area(alias)
        return area.field_put(area.field_pos(name), value)

    def seek(self, key, soft=None, last=False):
        return self.current.seek(key, self.softseek if soft is None else soft, bool(last))

    def set_deleted(self, hidden):
        self.hide_deleted = hidden
        for area in self.areas.values():
            area.hide_deleted = hidden

    def clear_relations(self):
        self.relations.pop(self.selected, None)

    def relation_at(self, ordinal):
        if type(ordinal) not in NUMERIC_TYPES:
            return None
        ordinal = int(ordinal)
        if ordinal < 0:
            return None
        relations = self.relations.get(self.selected, ())
        index = max(1, ordinal) - 1
        return relations[index] if index < len(relations) else None

    def relation_text(self, ordinal=None):
        relation = self.relation_at(ordinal)
        return relation.text if relation is not None else ""

    def relation_target(self, ordinal=None):
        relation = self.relation_at(ordinal)
        return relation.child if relation is not None else 0

    def set_relation(self, child, key, text="", *, additive=True, scope=None):
        parent = self.selected
        child = self.area_number(child)
        pending = [child]
        while pending:
            candidate = pending.pop()
            if candidate == parent:
                raise ValueError("Circular DBF relation")
            pending.extend(relation.child for relation in self.relations.get(candidate, ()))
        previous = self.relations.get(parent, ())
        relations = list(previous) if additive else []
        relations.append(Relation(child, key, text if isinstance(text, str) else ""))
        self.relations[parent] = relations
        destination = self.areas[child]
        old_scope = None
        scoped = scope is not None and destination.driver == "DBFCDX" and destination.index is not None
        if scoped:
            identity = destination.order_identity(destination.index)
            old_scope = destination.order_scopes.get(identity)
            destination.order_scopes[identity] = [scope, scope]
        try:
            self.refresh_relations(parent)
        except Exception:
            self.relations[parent] = previous
            if scoped:
                if old_scope is None:
                    destination.order_scopes.pop(identity)
                else:
                    destination.order_scopes[identity] = old_scope
            raise

    def refresh_relations(self, parent):
        for relation in self.relations.get(parent, ()):
            source = self.areas[parent]
            target = self.areas[relation.child]
            if not source.has_record():
                target.go_to(target.lastrec() + 1)
            else:
                value = relation.key()
                if target.index is not None:
                    target.seek(value, soft=False)
                elif type(value) in NUMERIC_TYPES:
                    target.go_to(int(value))
                else:
                    raise ValueError("An unindexed relation needs a record number")


DATABASE_FUNCTIONS = {
    "DBFSIZE": Database.tools_dbf_size,
    "DBFDSKSIZE": Database.tools_disk_size,
    "ORDSCOPE": Database.order_scope,
    "ORDDESTROY": Database.destroy_order,
    "FIELDNUM": Database.tools_field_number,
    "FCOUNT": lambda area: len(area.table.fields) if area.table is not None else 0,
    "FIELDTYPE": lambda area, number=None: area.tools_field_info(number, "kind", ""),
    "FIELDSIZE": lambda area, number=None: area.tools_field_info(number, "length", 0),
    "FIELDDECI": lambda area, number=None: area.tools_field_info(number, "decimals", 0),
    "DBCOMMIT": Database.flush,
    "DBAPPEND": Database.append,
    "RLOCK": Database.lock_record,
    "DBRLOCK": lambda area, record=None: area.lock_record(record, keep=record is not None),
    "DBRLOCKLIST": Database.record_locks,
    "DBRUNLOCK": Database.unlock_record,
    "HEADER": lambda area: len(area.table.header) if area.table is not None else 0,
    "RECSIZE": lambda area: area.table.record_size if area.table is not None else 0,
    "LUPDATE": Database.last_update,
    "FLOCK": Database.lock_table,
    "DBUNLOCK": Database.unlock,
    "FIELDPOS": Database.field_pos,
    "FIELDNAME": lambda area, number=None: area.tools_field_info(number, "name", ""),
    "DBSTRUCT": Database.structure,
    "DBCREATEINDEX": Database.create_index,
    "_PLYPPER_CREATE_TAG": Database.create_tag,
    "DBCLEARINDEX": Database.clear_index,
    "DBSETORDER": Database.set_order,
    "INDEXORD": Database.index_ord,
    "INDEXKEY": Database.index_key,
    "_PLYPPER_SET_INDEXES": Database.set_indexes,
    "_PLYPPER_ADD_INDEXES": Database.add_indexes,
    "DBGOTOP": Database.go_top,
    "DBGOBOTTOM": Database.go_bottom,
    "DBGOTO": Database.go_to,
    "DBSKIP": Database.skip,
    "DBFILTER": lambda area: area.filter_text,
    "DBCLEARFILTER": Database.set_filter,
    "_PLYPPER_CONTINUE": Database.continue_locate,
    "DBDELETE": Database.delete,
    "DBRECALL": Database.recall,
    "__DBPACK": Database.pack,
    "__DBZAP": Database.zap,
    "DBREINDEX": Database.reindex,
    "DELETED": Database.deleted,
    "FOUND": Database.found_key,
    "EOF": Database.eof,
    "BOF": Database.bof,
    "RECNO": Database.recno,
    "LASTREC": Database.lastrec,
    "RECCOUNT": lambda area: area.lastrec() if area.table is not None else 0,
}

WORK_AREA_FUNCTIONS = {
    "DBTABLEEXT": lambda areas: ".DBF",
    "DBCREATE": WorkAreas.create,
    "__DBCREATE": WorkAreas.create_from_structure,
    "__DBCOPYSTRUCT": WorkAreas.copy_structure,
    "__DBCOPYSTRUCTEXT": WorkAreas.copy_structure_extended,
    "RDDSETDEFAULT": WorkAreas.set_default_driver,
    "RDDLIST": WorkAreas.list_drivers,
    "RDDREGISTER": WorkAreas.register_driver,
    "RDDREGISTE": WorkAreas.register_driver,
    "MEMOSETSUPER": WorkAreas.set_memo_super,
    "INDEXEXT": WorkAreas.index_extension,
    "DBCLOSEAREA": WorkAreas.close_area,
    "_PLYPPER_CLOSE_ALIAS": WorkAreas.close_alias,
    "DBCLOSEALL": WorkAreas.close_all,
    "DBCOMMITALL": WorkAreas.commit_all,
    "DBUNLOCKALL": WorkAreas.unlock_all,
    "SELECT": WorkAreas.select,
    "ALIAS": WorkAreas.alias,
    "DBSEEK": WorkAreas.seek,
    "DBCLEARRELATION": WorkAreas.clear_relations,
    "DBRELATION": WorkAreas.relation_text,
    "DBRSELECT": WorkAreas.relation_target,
    "_PLYPPER_SET_DELETED": WorkAreas.set_deleted,
    "_PLYPPER_SET_EXCLUSIVE": WorkAreas.set_exclusive,
    "_PLYPPER_SET_UNIQUE": WorkAreas.set_unique,
}
