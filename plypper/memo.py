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


class FptMemoFile(MemoFile):
    @classmethod
    def create(cls, dbf, block_size=None, *, extension=None):
        header_size = FPT_HEADER if block_size is None and extension is None else FLEX_HEADER
        path = cls.memo_path(dbf, extension)
        return cls.empty(path, header_size, block_size, flex=extension is not None)

    @classmethod
    def empty(cls, path, header_size, block_size, *, flex):
        block_size = FPT_BLOCK if block_size is None else block_size
        first_block = (header_size + block_size - 1) // block_size
        data = bytearray(first_block * block_size)
        struct.pack_into(">I2xH", data, 0, first_block, block_size)
        if flex:
            data[FPT_HEADER:FPT_HEADER + len(FLEX_MARKER)] = FLEX_MARKER
        return cls(path, data, True)

    @classmethod
    def read(cls, dbf, *, extension=None):
        path = cls.memo_path(dbf, extension)
        data = bytearray(path.read_bytes())
        if len(data) < FPT_HEADER or struct.unpack_from(">H", data, 6)[0] < 8:
            raise ValueError(f"Invalid FPT memo header: {path}")
        memo = cls(path, data, False)
        if memo.flex and len(data) < FLEX_HEADER:
            raise ValueError(f"Truncated FlexFile memo header: {path}")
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

    def cleared(self):
        return self.empty(self.path, FLEX_HEADER, self.block_size, flex=self.flex)

    @property
    def block_size(self):
        return struct.unpack_from(">H", self.data, 6)[0]

    def text(self, raw_pointer):
        pointer = int(raw_pointer.strip() or b"0")
        if not pointer:
            return ""
        start = pointer * self.block_size
        if start < (FLEX_HEADER if self.flex else FPT_HEADER) or start + 8 > len(self.data):
            raise ValueError(f"Invalid FPT memo pointer {pointer}: {self.path}")
        kind, length = struct.unpack_from(">II", self.data, start)
        if kind != FPT_TEXT or start + 8 + length > len(self.data):
            raise ValueError(f"Unsupported or truncated FPT memo {pointer}: {self.path}")
        return self.data[start + 8:start + 8 + length].decode("cp437")

    def store(self, raw_pointer, value):
        if not value:
            return b" " * len(raw_pointer)
        if self.text(raw_pointer) == value:
            return raw_pointer
        block = self.block_size
        payload = value.encode("cp437")
        next_block, = struct.unpack_from(">I", self.data)
        pointer = max(next_block, (len(self.data) + block - 1) // block)
        end = pointer + (8 + len(payload) + block - 1) // block
        self.data.extend(bytes(end * block - len(self.data)))
        struct.pack_into(">I", self.data, 0, end)
        start = pointer * block
        struct.pack_into(">II", self.data, start, FPT_TEXT, len(payload))
        self.data[start + 8:start + 8 + len(payload)] = payload
        self.dirty = True
        return str(pointer).encode("ascii").rjust(len(raw_pointer))
