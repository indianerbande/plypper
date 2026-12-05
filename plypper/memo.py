"""DBT, FPT, and FlexFile memo storage."""

from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import struct

from .storage import data_path


BLOCK_SIZE = 512
FIRST_BLOCK = 3
END_TEXT = b"\x1a"
NEXT_BLOCK = struct.Struct("<I")


class MemoText(str):
    """Text read directly from a DBF memo field (Clipper type M)."""


def character_value(value):
    """Assignment to a Clipper variable or a function result clears the memo type."""
    return str(value) if isinstance(value, MemoText) else value


@dataclass
class MemoFile:
    path: Path
    data: bytearray
    dirty: bool

    @contextmanager
    def append_blocks(self):
        """Roll back memo allocations made for a new record if insertion fails."""
        length, next_block, dirty = len(self.data), self.data[:4], self.dirty
        try:
            yield
        except BaseException:
            del self.data[length:]
            self.data[:4] = next_block
            self.dirty = dirty
            raise

    @classmethod
    def create(cls, dbf, first_block=FIRST_BLOCK):
        header = bytearray(BLOCK_SIZE)
        NEXT_BLOCK.pack_into(header, 0, first_block)
        return cls(data_path(dbf.with_suffix(".DBT"), ".DBT"), header, True)

    @classmethod
    def read(cls, dbf):
        path = data_path(dbf.with_suffix(".DBT"), ".DBT")
        data = bytearray(path.read_bytes())
        if len(data) < BLOCK_SIZE:
            raise ValueError(f"Invalid DBT header: {path}")
        return cls(path, data, False)

    def bounds(self, pointer):
        start = pointer * BLOCK_SIZE
        end = self.data.find(END_TEXT, start)
        if pointer < 1 or end < 0:
            raise ValueError(f"Invalid DBT memo pointer {pointer}: {self.path}")
        return start, end

    def text(self, raw_pointer):
        pointer = int(raw_pointer.strip() or b"0")
        if pointer == 0:
            return ""
        start, end = self.bounds(pointer)
        return self.data[start:end].decode("cp437")

    def store(self, raw_pointer, value):
        text = value.encode("cp437").split(END_TEXT, 1)[0]
        if not text:
            return b" " * len(raw_pointer)
        payload = text + END_TEXT
        blocks = (len(payload) + BLOCK_SIZE - 1) // BLOCK_SIZE
        pointer = int(raw_pointer.strip() or b"0")
        if pointer:
            start, end = self.bounds(pointer)
            if text == self.data[start:end]:
                return raw_pointer
            if end // BLOCK_SIZE - pointer + 1 < blocks:
                pointer = 0
        if not pointer:
            next_block, = NEXT_BLOCK.unpack_from(self.data)
            pointer = max(next_block, (len(self.data) + BLOCK_SIZE - 1) // BLOCK_SIZE)
            NEXT_BLOCK.pack_into(self.data, 0, pointer + blocks)
        start = pointer * BLOCK_SIZE
        if len(self.data) < start:
            self.data.extend(b"\x00" * (start - len(self.data)))
        self.data[start:start + len(payload)] = payload
        self.dirty = True
        return str(pointer).encode("ascii").rjust(len(raw_pointer))


class MdxMemoFile(MemoFile):
    """Length-prefixed dBASE IV DBT blocks used by DBFMDX."""

    HEADER = struct.Struct("<HHI")

    @classmethod
    def create(cls, dbf):
        data = bytearray(BLOCK_SIZE)
        NEXT_BLOCK.pack_into(data, 0, 1)
        name = dbf.stem.upper().encode("cp437")[:8]
        data[8:8 + len(name)] = name
        struct.pack_into("<H", data, 20, BLOCK_SIZE)
        return cls(data_path(dbf.with_suffix(".DBT"), ".DBT"), data, True)

    @property
    def block_size(self):
        size, = struct.unpack_from("<H", self.data, 20)
        if size < 32 or size % 32:
            raise ValueError(f"Invalid dBASE IV DBT block size: {self.path}")
        return size

    def bounds(self, pointer):
        start = pointer * self.block_size
        if pointer < 1 or start + self.HEADER.size > len(self.data):
            raise ValueError(f"Invalid dBASE IV DBT memo pointer {pointer}: {self.path}")
        kind, offset, length = self.HEADER.unpack_from(self.data, start)
        if kind != 0xffff or not self.HEADER.size <= offset <= length <= len(self.data) - start:
            raise ValueError(f"Invalid dBASE IV DBT memo: {self.path}")
        return start + offset, start + length

    def store(self, raw_pointer, value):
        if not value:
            return b" " * len(raw_pointer)
        text = value.encode("cp437")
        block = self.block_size
        length = self.HEADER.size + len(text)
        blocks = (length + block - 1) // block
        pointer = int(raw_pointer.strip() or b"0")
        if pointer:
            begin, end = self.bounds(pointer)
            if text == self.data[begin:end]:
                return raw_pointer
            if (end - 1) // block - pointer + 1 < blocks:
                pointer = 0
        if not pointer:
            next_block, = NEXT_BLOCK.unpack_from(self.data)
            pointer = max(next_block, (len(self.data) + block - 1) // block)
            NEXT_BLOCK.pack_into(self.data, 0, pointer + blocks)
        start = pointer * block
        if len(self.data) < start:
            self.data.extend(bytes(start - len(self.data)))
        self.data[start:start + length] = self.HEADER.pack(0xffff, self.HEADER.size, length) + text
        self.dirty = True
        return str(pointer).encode("ascii").rjust(len(raw_pointer))


FPT_HEADER = 512
FPT_BLOCK = 64
FPT_TEXT = 1
FLEX_MARKER = b"FlexFile3\x03"
FLEX_HEADER = FPT_HEADER * 2
FLEX_ROOT_POINTER = 536
FLEX_BLOCK_SIZE = 540
FPT_ENTRY = struct.Struct(">II")


class FptMemoFile(MemoFile):
    @classmethod
    def create(cls, dbf, block_size=None, *, extension=None):
        header_size = FPT_HEADER if block_size is None and extension is None else FLEX_HEADER
        path = cls.memo_path(dbf, extension)
        return cls.empty(path, header_size, block_size, flex=extension is not None)

    @classmethod
    def empty(cls, path, header_size, block_size, *, flex):
        block_size = FPT_BLOCK if block_size is None else block_size
        stride = block_size or 1
        first_block = (header_size + stride - 1) // stride
        data = bytearray(first_block * stride)
        struct.pack_into(">I2xH", data, 0, first_block, block_size)
        if flex:
            data[FPT_HEADER:FPT_HEADER + len(FLEX_MARKER)] = FLEX_MARKER
            if not block_size:
                struct.pack_into("<H", data, FLEX_BLOCK_SIZE, stride)
        return cls(path, data, True)

    @classmethod
    def read(cls, dbf, *, extension=None):
        return cls.read_file(cls.memo_path(dbf, extension))

    @classmethod
    def read_file(cls, path):
        data = bytearray(path.read_bytes())
        if len(data) < FPT_HEADER:
            raise ValueError(f"Invalid FPT memo header: {path}")
        memo = cls(path, data, False)
        if len(data) < memo.header_size or (not memo.flex and memo.block_size < 8):
            raise ValueError(f"Invalid FPT memo header: {path}")
        return memo

    @staticmethod
    def memo_path(dbf, extension):
        extension = ".FPT" if extension is None else extension
        if extension.upper() not in (".FPT", ".DBV"):
            raise ValueError(f"Unsupported DBFMEMO extension: {extension}")
        return data_path(dbf.with_suffix(extension), "")

    @property
    def flex(self):
        return self.data[FPT_HEADER:FPT_HEADER + len(FLEX_MARKER)] == FLEX_MARKER

    @property
    def header_size(self):
        return FLEX_HEADER if self.flex else FPT_HEADER

    def cleared(self):
        return self.empty(self.path, FLEX_HEADER, self.block_size, flex=self.flex)

    @property
    def block_size(self):
        size = struct.unpack_from(">H", self.data, 6)[0]
        if not size and self.flex:
            return struct.unpack_from("<H", self.data, FLEX_BLOCK_SIZE)[0] or 1
        return size

    def text(self, raw_pointer):
        return self.blob_bytes(self.pointer(raw_pointer)).decode("cp437")

    @staticmethod
    def pointer(raw):
        return int(raw.strip() or b"0")

    def blob_bytes(self, pointer):
        if not pointer:
            return b""
        kind, payload = self.entry(pointer)
        if kind not in (0, FPT_TEXT):
            raise ValueError(f"Unsupported FPT memo {pointer}: {self.path}")
        return payload

    def entry(self, pointer):
        start = pointer * self.block_size
        begin = start + FPT_ENTRY.size
        if start < self.header_size or begin > len(self.data):
            raise ValueError(f"Invalid FPT memo pointer {pointer}: {self.path}")
        kind, length = FPT_ENTRY.unpack_from(self.data, start)
        if begin + length > len(self.data):
            raise ValueError(f"Truncated FPT memo {pointer}: {self.path}")
        return kind, bytes(self.data[begin:begin + length])

    def store(self, raw_pointer, value):
        if not value:
            return b" " * len(raw_pointer)
        return self.store_bytes(raw_pointer, value.encode("cp437"))

    def store_bytes(self, raw_pointer, payload):
        old = self.pointer(raw_pointer)
        if old and self.entry(old) == (FPT_TEXT, payload):
            return raw_pointer
        pointer = self.append_entry(FPT_TEXT, payload)
        return str(pointer).encode("ascii").rjust(len(raw_pointer))

    def append_entry(self, kind, payload):
        block = self.block_size
        next_block, = struct.unpack_from(">I", self.data)
        pointer = max(next_block, (len(self.data) + block - 1) // block)
        end = pointer + (FPT_ENTRY.size + len(payload) + block - 1) // block
        self.data.extend(bytes(end * block - len(self.data)))
        struct.pack_into(">I", self.data, 0, end)
        start = pointer * block
        begin = start + FPT_ENTRY.size
        FPT_ENTRY.pack_into(self.data, start, kind, len(payload))
        self.data[begin:begin + len(payload)] = payload
        self.dirty = True
        return pointer

    @property
    def root_pointer(self):
        return struct.unpack_from("<I", self.data, FLEX_ROOT_POINTER)[0]

    def set_root_pointer(self, pointer):
        struct.pack_into("<I", self.data, FLEX_ROOT_POINTER, pointer)
        self.dirty = True
