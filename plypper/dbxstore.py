"""CA-Clipper DBXStore files and session-local DBX handles."""

from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
import struct
from typing import BinaryIO

from .dates import ClipperDate
from .dbxstore_values import (
    FLOAT, compress, decode_array, decompress, encode_array, pack_date, unpack_date,
)
from .locking import TableLockedError, TableLocks, acquire
from .numeric import NUMERIC_TYPES
from .storage import FilePaths, atomic_write


SIGNATURE = b"JMS\x00BIN\x00"
VERSION = 142
SECTOR = 512
FIRST_PAGE = 4 * SECTOR
PAGES = 256
SLOTS = 2048
HEADER = struct.Struct("<8sHHIII")
ENTRY = struct.Struct("<IH")
KEY = struct.Struct("<I")
OFFSET_MASK = 0x0FFFFFFF
MAX_HANDLES = 10

BAD_ARGUMENT = -128
BAD_FORMAT = -122
STORE_FULL = -121
ACCESS_DENIED = -5
MISSING_FILE = -2


class DbxError(ValueError):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def number(value):
    if type(value) not in NUMERIC_TYPES:
        raise DbxError(BAD_ARGUMENT)
    return int(value)


def key_number(value):
    if not isinstance(value, str) or len(value) != KEY.size:
        raise DbxError(BAD_ARGUMENT)
    result = KEY.unpack(value.encode("cp437"))[0]
    if not 0 < result < SLOTS * PAGES:
        raise DbxError(BAD_ARGUMENT)
    return result


def key_value(slot):
    return KEY.pack(slot).decode("cp437")


class DbxImage:
    def __init__(self, data):
        self.data = bytearray(data)
        if len(data) < FIRST_PAGE:
            raise DbxError(BAD_FORMAT)
        magic, version, self.slots, self.maximum, self.end, self.free = HEADER.unpack_from(data)
        if (magic != SIGNATURE or version > VERSION or self.slots != SLOTS
                or self.maximum >= PAGES * self.slots or self.free > self.maximum
                or not FIRST_PAGE <= self.end <= min(len(data), OFFSET_MASK)):
            raise DbxError(BAD_FORMAT)

    @classmethod
    def empty(cls):
        end = FIRST_PAGE + SLOTS * ENTRY.size
        data = bytearray(end)
        HEADER.pack_into(data, 0, SIGNATURE, VERSION, SLOTS, 0, end, 0)
        data[SECTOR] = FIRST_PAGE // SECTOR
        return cls(data)

    def write(self, path):
        struct.pack_into("<III", self.data, 12, self.maximum, self.end, self.free)
        atomic_write(path, self.data)

    def page(self, index, create=False):
        if not 0 <= index < PAGES:
            raise DbxError(STORE_FULL)
        pointer = SECTOR + 3 * index
        start = int.from_bytes(self.data[pointer:pointer + 3], "little") * SECTOR
        size = self.slots * ENTRY.size
        if start:
            if start < FIRST_PAGE or start + size > self.end:
                raise DbxError(BAD_FORMAT)
        elif create:
            start = (self.end + SECTOR - 1) // SECTOR * SECTOR
            self.append_bytes(bytes(start - self.end + size))
            self.data[pointer:pointer + 3] = (start // SECTOR).to_bytes(3, "little")
        return start

    def entry_offset(self, slot, create=False):
        page, index = divmod(slot, self.slots)
        start = self.page(page, create)
        return start + index * ENTRY.size if start else 0

    def descriptor(self, slot):
        if not 1 <= slot <= self.maximum:
            return 0, 0
        offset = self.entry_offset(slot)
        return ENTRY.unpack_from(self.data, offset) if offset else (0, 0)

    def append_bytes(self, data):
        start = self.end
        end = start + len(data)
        if end > OFFSET_MASK:
            raise DbxError(STORE_FULL)
        if end > len(self.data):
            self.data.extend(bytes(end - len(self.data)))
        self.data[start:end] = data
        self.end = end
        return start

    def payload(self, descriptor, length):
        if not length:
            return b""
        address = descriptor & OFFSET_MASK
        if address < FIRST_PAGE or address + length > self.end:
            raise DbxError(BAD_FORMAT)
        data = bytes(self.data[address:address + length])
        return decompress(data) if descriptor >> 24 & 0x30 == 0x20 else data

    def string_descriptor(self, data, compression):
        if len(data) > 65535:
            raise DbxError(BAD_ARGUMENT)
        if not data:
            return 0x80000000, 0
        packed = compress(data) if compression else data
        flag = 0xA0000000 if len(packed) < len(data) else 0x80000000
        return flag | self.append_bytes(packed), len(packed)

    def value_descriptor(self, value, compression, raw):
        if isinstance(value, str):
            return self.string_descriptor(value.encode("cp437"), compression)
        if type(value) is list:
            if raw:
                if not value or any(not isinstance(chunk, str) for chunk in value):
                    raise DbxError(BAD_ARGUMENT)
                chunks = [chunk.encode("cp437") for chunk in value]
                decode_array(b"".join(chunks))
            else:
                chunks = [encode_array(value)]
            descriptors = b"".join(ENTRY.pack(*self.string_descriptor(chunk, compression)) for chunk in chunks)
            if len(descriptors) > 65535:
                raise DbxError(BAD_ARGUMENT)
            return 0x60000000 | self.append_bytes(descriptors), len(descriptors)
        if value is None:
            return 0x10000000, 0
        if type(value) is bool:
            return 0x11000000 | int(value), 0
        if type(value) is ClipperDate:
            return 0x40000000 | pack_date(value), 0
        if type(value) is int and -32768 <= value <= 32767:
            return 0x13000000 | (value & 65535), 65535 if value < 0 else 0
        if type(value) in NUMERIC_TYPES:
            return 0x30000000 | self.append_bytes(FLOAT.pack(value)), FLOAT.size
        raise DbxError(BAD_ARGUMENT)

    def value(self, slot, raw=False):
        descriptor, length = self.descriptor(slot)
        kind = descriptor >> 28
        if kind in (6, 7):
            address = descriptor & OFFSET_MASK
            if (not length or length % ENTRY.size or address < FIRST_PAGE or address + length > self.end):
                raise DbxError(BAD_FORMAT)
            descriptors = ENTRY.iter_unpack(self.data[address:address + length])
            chunks = [self.payload(code, size) for code, size in descriptors]
            if raw:
                return [chunk.decode("cp437") for chunk in chunks]
            return decode_array(b"".join(chunks))
        if kind >= 8:
            return self.payload(descriptor, length).decode("cp437")
        if kind == 3 and length == FLOAT.size:
            return Decimal(str(FLOAT.unpack(self.payload(descriptor, length))[0]))
        if kind in (4, 5):
            return unpack_date(descriptor & OFFSET_MASK)
        tag = descriptor >> 24
        if tag == 0x10:
            return None
        if tag == 0x11:
            return bool(descriptor & 255)
        if tag == 0x13:
            return struct.unpack("<i", struct.pack("<HH", descriptor & 65535, length))[0]
        raise DbxError(BAD_FORMAT)

    def value_type(self, slot):
        descriptor, _ = self.descriptor(slot)
        if descriptor >> 24 == 0x13:
            return "N"
        if descriptor >> 24 == 0x11:
            return "L"
        if descriptor >> 24 == 0x10:
            return "U"
        return {3: "N", 4: "D", 5: "D", 6: "A", 7: "A",
                8: "C", 9: "C", 10: "C", 11: "C", 12: "M", 13: "M", 14: "M", 15: "M"}.get(
                    descriptor >> 28, "E")

    def add(self, value, compression, raw):
        if self.free:
            slot = self.free
            offset = self.entry_offset(slot)
            next_free, _ = self.descriptor(slot)
            if not offset or next_free >= self.maximum + 1 or next_free == slot:
                raise DbxError(BAD_FORMAT)
            self.free = next_free
        else:
            slot = self.maximum + 1
            offset = self.entry_offset(slot, create=True)
            self.maximum = slot
        ENTRY.pack_into(self.data, offset, *self.value_descriptor(value, compression, raw))
        return slot

    def replace(self, slot, value, compression):
        if self.value_type(slot) == "E":
            raise DbxError(BAD_FORMAT)
        ENTRY.pack_into(self.data, self.entry_offset(slot), *self.value_descriptor(value, compression, False))

    def delete(self, slot):
        if self.value_type(slot) == "E":
            raise DbxError(BAD_FORMAT)
        KEY.pack_into(self.data, self.entry_offset(slot), self.free)
        self.free = slot


@dataclass
class DbxHandle:
    path: Path
    locks: TableLocks
    writable: bool
    slot: int = 1
    compression: bool = True
    bof: bool = False
    eof: bool = False
    error: int = 0
    write_lease: BinaryIO | None = None

    def close(self):
        if self.write_lease is not None:
            self.write_lease.close()
        self.locks.close()


class DbxStores:
    def __init__(self):
        self.handles = {}
        self.last_error = 0

    def close_all(self):
        for handle in self.handles.values():
            handle.close()
        self.handles.clear()

    def open(self, name, mode, create):
        if not isinstance(name, str) or not name:
            raise DbxError(BAD_ARGUMENT)
        mode = number(mode)
        if not 0 <= mode <= 0xFF or mode & 15 not in (0, 1, 2):
            raise DbxError(BAD_ARGUMENT)
        slot = next((index for index in range(MAX_HANDLES) if index not in self.handles), None)
        if slot is None:
            raise DbxError(ACCESS_DENIED)
        path = FilePaths.native(name).resolve()
        if not create and not path.is_file():
            raise DbxError(MISSING_FILE)
        locks = TableLocks(path, shared=not create and mode & 112 != 16)
        try:
            with locks.serialize("write"):
                if create:
                    DbxImage.empty().write(path)
                else:
                    DbxImage(path.read_bytes())
            if create and mode & 112 != 16:
                # The original keeps the created file open in the requested access mode.
                locks.close()
                locks = TableLocks(path, shared=True)
        except BaseException:
            locks.close()
            raise
        self.handles[slot] = DbxHandle(path, locks, writable=bool(mode & 3))
        return slot

    def invoke(self, name, *args):
        handle = None
        try:
            if name == "DBXVERSION":
                return VERSION
            if name == "DBXERROR":
                return self.handles[number(args[0])].error if args and args[0] is not None else self.last_error
            if name in ("DBXCREATE", "DBXOPEN"):
                result = self.open(*args, create=name == "DBXCREATE")
            else:
                handle_number = number(args[0])
                handle = self.handles[handle_number]
                result = self.operation(name, handle_number, handle, *args[1:])
        except DbxError as error:
            self.last_error = error.code
        except TableLockedError:
            self.last_error = ACCESS_DENIED
        except OSError as error:
            self.last_error = -2 if isinstance(error, FileNotFoundError) else ACCESS_DENIED
        except (IndexError, KeyError, TypeError, UnicodeError, RecursionError, OverflowError):
            self.last_error = BAD_ARGUMENT
        except (ValueError, struct.error):
            self.last_error = BAD_FORMAT
        else:
            self.last_error = 0
            if handle is not None:
                handle.error = 0
            return result
        if handle is not None:
            handle.error = self.last_error
        return self.last_error

    def operation(self, name, handle_number, handle, *args):
        if name == "DBXCLOSE":
            handle.close()
            del self.handles[handle_number]
            return 0
        if name == "DBXBOF":
            return handle.bof
        if name == "DBXEOF":
            return handle.eof
        if name == "DBXCURRENT":
            return key_value(handle.slot)
        if name == "DBXNUMB":
            return handle.slot
        if name == "DBXMODE":
            previous = int(handle.compression)
            if args:
                mode = number(args[0])
                if mode not in (0, 1):
                    raise DbxError(BAD_ARGUMENT)
                handle.compression = bool(mode)
            return previous
        if name == "DBX_LOCK":
            if handle.write_lease is None:
                handle.write_lease = acquire(handle.locks.directory / "dbx-write")
                if handle.write_lease is None:
                    raise DbxError(ACCESS_DENIED)
            return 0
        if name == "DBX_UNLOCK":
            if handle.write_lease is not None:
                handle.write_lease.close()
                handle.write_lease = None
            return 0
        with handle.locks.serialize("write"):
            image = DbxImage(handle.path.read_bytes())
            if name in ("DBXADD", "DBXRAWADD", "DBXDELETE", "DBXREPLACE"):
                return self.mutate(name, handle, image, *args)
            return self.read(name, handle, image, *args)

    @staticmethod
    def mutate(name, handle, image, *args):
        if not handle.writable:
            raise DbxError(ACCESS_DENIED)
        temporary_lease = None
        if handle.write_lease is None:
            temporary_lease = acquire(handle.locks.directory / "dbx-write")
            if temporary_lease is None:
                raise DbxError(ACCESS_DENIED)
        try:
            if name in ("DBXADD", "DBXRAWADD"):
                slot = image.add(args[0], handle.compression, name == "DBXRAWADD")
                result = key_value(slot)
            else:
                slot = key_number(args[0]) if args and args[0] is not None else handle.slot
                if name == "DBXDELETE":
                    image.delete(slot)
                else:
                    image.replace(slot, args[1], handle.compression)
                result = 0
            image.write(handle.path)
            handle.slot = slot
            handle.bof = handle.eof = False
            return result
        finally:
            if temporary_lease is not None:
                temporary_lease.close()

    @staticmethod
    def read(name, handle, image, *args):
        if name == "DBXMAXNUMB":
            return image.maximum
        if name == "DBXSKIP":
            target = handle.slot + number(args[0] if args else 1)
            handle.bof, handle.eof = target < 1, target > image.maximum
            handle.slot = max(1, min(target, image.maximum))
            return 0
        if name == "DBXGOTOP":
            handle.slot = 1
        elif name in ("DBXGOBOTTOM", "DBXGOBOTTO"):
            handle.slot = image.maximum
        elif args and args[0] is not None:
            handle.slot = key_number(args[0])
        handle.bof = handle.eof = False
        if name in ("DBXGOTOP", "DBXGOBOTTOM", "DBXGOBOTTO", "DBXGOTO"):
            return 0
        if name == "DBXTYPE":
            return image.value_type(handle.slot)
        return image.value(handle.slot, raw=name == "DBXRAWGET")


def operation(name):
    def dispatch(vm, *args):
        return vm.dbx_stores.invoke(name, *args)
    return dispatch


DBX_FUNCTIONS = {name: operation(name) for name in (
    "DBXCREATE", "DBXOPEN", "DBXCLOSE", "DBXADD", "DBXGET", "DBXRAWADD", "DBXRAWGET",
    "DBXDELETE", "DBXREPLACE", "DBXVERSION", "DBXERROR", "DBXBOF", "DBXEOF", "DBXGOTOP",
    "DBXGOBOTTOM", "DBXGOBOTTO", "DBXGOTO", "DBXSKIP", "DBXCURRENT", "DBXTYPE", "DBXNUMB",
    "DBXMAXNUMB", "DBXMODE", "DBX_LOCK", "DBX_UNLOCK",
)}
