"""Reader and writer for Clipper's OEM DBF tables."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path
import re
import struct

from .dates import ClipperDate
from .memo import FLEX_HEADER, FptMemoFile, MdxMemoFile, MemoFile, MemoText
from .numeric import NUMERIC_TYPES, rounded_number
from .storage import atomic_write, atomic_write_group, data_path, recover_table


HEADER_SIZE = 32
FIELD_SIZE = 32
DBF_OEM = 0x03
DBF_MEMO = 0x83
DBF_FPT = 0xF5
DBF_MDX = 0x0B
DBF_MDX_MEMO = 0x8B
FIELD_NAME = re.compile(r"[A-Z_][A-Z0-9_]{0,9}")


def is_dbf(name=None):
    if not isinstance(name, str) or not name:
        return False
    try:
        with data_path(name, "").open("rb") as source:
            return source.read(1) in (b"\x03", b"\x83")
    except OSError:
        return False


class FieldTypeError(ValueError):
    pass


@dataclass(frozen=True)
class Field:
    name: str
    kind: str
    length: int
    offset: int
    decimals: int

    @classmethod
    def from_definition(cls, name, kind, length, decimals, offset):
        if not FIELD_NAME.fullmatch(name):
            raise ValueError(f"Invalid DBF field name: {name}")
        if (kind not in ("C", "N", "L", "D", "M") or type(decimals) is not int
                or (kind != "N" and decimals != 0)):
            raise ValueError(f"Unsupported DBF field type: {kind} with {decimals} decimals")
        limit = {"C": 255, "N": 20, "L": 1, "D": 8, "M": 10}[kind]
        if (type(length) is not int or not 1 <= length <= limit or not 0 <= decimals < length
                or (kind in ("D", "M") and length != limit)):
            raise ValueError(f"Invalid DBF field length: {length}")
        return cls(name, kind, length, offset, decimals)

    @property
    def span(self):
        return slice(self.offset, self.offset + self.length)

    def decode(self, raw):
        if self.kind == "C":
            return raw.decode("cp437")
        if self.kind == "L":
            return raw in (b"T", b"t", b"Y", b"y")
        if self.kind == "D":
            return ClipperDate.from_dbf(raw)
        if self.decimals:
            return Decimal(raw.strip().decode("ascii") or "0")
        return int(raw.strip() or b"0")

    def encode(self, value):
        if self.kind == "C" and isinstance(value, str):
            return value.encode("cp437")[:self.length].ljust(self.length)
        if self.kind == "L" and type(value) is bool:
            return b"T" if value else b"F"
        if self.kind == "D" and isinstance(value, ClipperDate):
            return value.dbf_text().encode("ascii")
        if self.kind == "N" and type(value) in NUMERIC_TYPES:
            rounded = self.round_number(value)
            raw = format(rounded, "f").encode("ascii")
            if len(raw) <= self.length:
                return raw.rjust(self.length)
            raise ValueError(f"Value does not fit DBF field {self.name}")
        raise FieldTypeError(f"Value does not match DBF field {self.name}")

    def round_number(self, value):
        return rounded_number(value, self.decimals)


@dataclass
class Table:
    path: Path
    fields: list
    header: bytearray
    record_size: int
    records: list
    memo: MemoFile | None

    @classmethod
    def create(cls, path, definitions, *, cdx=False, mdx=False, memo_block=None, memo_extension=None):
        fields = []
        descriptors = bytearray()
        record_size = 1
        for name, kind, length, decimals in definitions:
            field = Field.from_definition(name.upper(), kind.upper(), length, decimals, record_size)
            descriptor = bytearray(FIELD_SIZE)
            descriptor[:len(field.name)] = field.name.encode("ascii")
            descriptor[11] = ord(field.kind)
            descriptor[16] = field.length
            descriptor[17] = field.decimals
            descriptors.extend(descriptor)
            fields.append(field)
            record_size += field.length
        header = bytearray(HEADER_SIZE) + descriptors + b"\r\x00"
        if not fields or len(header) > 65535 or record_size > 65535:
            raise ValueError("Invalid DBF table dimensions")
        if len({field.name for field in fields}) != len(fields):
            raise ValueError("Duplicate DBF field name")
        memo = None
        if any(field.kind == "M" for field in fields):
            if cdx or memo_extension is not None:
                memo = FptMemoFile.create(path, memo_block, extension=memo_extension)
            else:
                memo = (MdxMemoFile if mdx else MemoFile).create(path)
        if mdx:
            header[0] = DBF_MDX_MEMO if memo is not None else DBF_MDX
        else:
            memo_header = DBF_FPT if cdx and memo_extension is None else DBF_MEMO
            header[0] = memo_header if memo is not None else DBF_OEM
        return cls(path, fields, header, record_size, [], memo)

    @classmethod
    def read(cls, path, *, cdx=False, mdx=False, memo_extension=None, recover=True):
        if recover:
            recover_table(path)
        data = path.read_bytes()
        memo_types = {DBF_FPT: FptMemoFile} if cdx else {DBF_MEMO: MemoFile}
        table_types = {DBF_OEM}
        if mdx:
            table_types.add(DBF_MDX)
            memo_types[DBF_MDX_MEMO] = MdxMemoFile
        if memo_extension is not None:
            memo_types[DBF_MEMO] = FptMemoFile
        if len(data) < HEADER_SIZE or data[0] not in table_types | memo_types.keys():
            raise ValueError(f"Unsupported DBF header in {path}")
        count, header_size, record_size = struct.unpack_from("<IHH", data, 4)
        end = header_size + count * record_size
        if header_size < HEADER_SIZE + FIELD_SIZE + 1 or end > len(data):
            raise ValueError(f"Invalid or truncated DBF: {path}")
        fields = []
        offset = HEADER_SIZE
        record_offset = 1
        while offset < header_size and data[offset] != 13:
            if offset + FIELD_SIZE >= header_size:
                raise ValueError(f"Invalid DBF field descriptors in {path}")
            descriptor = data[offset:offset + FIELD_SIZE]
            name = descriptor[:11].partition(b"\0")[0].rstrip().decode("ascii").upper()
            field = Field.from_definition(name, chr(descriptor[11]), *descriptor[16:18], record_offset)
            fields.append(field)
            offset += FIELD_SIZE
            record_offset += field.length
        if (not fields or len({field.name for field in fields}) != len(fields)
                or offset == header_size or record_offset != record_size):
            raise ValueError(f"Invalid DBF record layout in {path}")
        records = [
            bytearray(data[start:start + record_size])
            for start in range(header_size, end, record_size)
        ]
        if any(record[0] not in b" *" for record in records):
            raise ValueError(f"Invalid DBF record marker in {path}")
        has_memo = any(field.kind == "M" for field in fields)
        memo_type = memo_types.get(data[0])
        if has_memo != (memo_type is not None):
            raise ValueError(f"Inconsistent DBF memo declaration: {path}")
        if memo_type is FptMemoFile:
            memo = memo_type.read(path, extension=memo_extension)
        else:
            memo = memo_type.read(path) if memo_type is not None else None
        return cls(path, fields, bytearray(data[:header_size]), record_size, records, memo)

    def pending_files(self):
        today = date.today()
        self.header[1:4] = bytes((today.year % 100, today.month, today.day))
        struct.pack_into("<IHH", self.header, 4, len(self.records), len(self.header), self.record_size)
        files = []
        if self.memo is not None and self.memo.dirty:
            files.append((self.memo.path, self.memo.data))
        files.append((self.path, b"".join((self.header, *self.records, b"\x1a"))))
        return files

    def write(self, related=()):
        atomic_write_group([*related, *self.pending_files()], self.path)
        if self.memo is not None:
            self.memo.dirty = False

    def field_value(self, field, raw):
        if field.kind == "M":
            return MemoText(self.memo.text(raw))
        return field.decode(raw)

    def field_bytes(self, field, value, previous):
        if field.kind == "M":
            if isinstance(value, str):
                return self.memo.store(previous, value)
            if isinstance(value, bytes) and isinstance(self.memo, FptMemoFile):
                return self.memo.store_bytes(previous, value)
        return field.encode(value)

    def transfer_fields(self, source, names=None):
        selected = set(names) if names else None
        source_fields = {field.name: field for field in source.fields}
        pairs = [(source_fields[field.name], field) for field in self.fields
                 if field.name in source_fields and (selected is None or field.name in selected)]
        if any(source_field.kind != target_field.kind for source_field, target_field in pairs):
            raise FieldTypeError("DBF transfer fields have different types")
        return pairs

    def transfer_record(self, source, original, fields):
        record = bytearray(b" " * self.record_size)
        record[0] = original[0]
        for source_field, target_field in fields:
            raw = original[source_field.span]
            # Memo pointers are local to their table, even with identical field layouts.
            if (source_field.kind == "M" or source_field.length != target_field.length
                    or source_field.decimals != target_field.decimals):
                value = source.field_value(source_field, raw)
                raw = self.field_bytes(target_field, value, record[target_field.span])
            record[target_field.span] = raw
        return record

    def field(self, number):
        if type(number) is not int or not 1 <= number <= len(self.fields):
            raise ValueError(f"Invalid DBF field number: {number}")
        return self.fields[number - 1]


class BlobTable(Table):
    """A DBFBLOB work area stores FlexFile blocks without a DBF record file."""

    @classmethod
    def create(cls, path, definitions, *, memo_block=None, **_):
        memo = FptMemoFile.empty(path, FLEX_HEADER, memo_block or 0, flex=True)
        return cls(path, [], bytearray(), 0, [], memo)

    @classmethod
    def read(cls, path, **_):
        memo = FptMemoFile.read_file(path)
        if not memo.flex:
            raise ValueError(f"Invalid DBFBLOB file: {path}")
        return cls(path, [], bytearray(), 0, [], memo)

    def write(self, related=()):
        if self.memo.dirty:
            atomic_write(self.path, self.memo.data)
            self.memo.dirty = False
