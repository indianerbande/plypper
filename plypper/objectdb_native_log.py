"""Read CA-Clipper ObjectDB transaction logs without changing the files."""

from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from struct import Struct

from .dates import ClipperDate
from .dbf import Table
from .numeric import FormattedNumber
from .storage import data_path


LOG_FIELDS = (
    ("TABLE", "C", 8, 0), ("RECORD", "N", 10, 0),
    ("PREIMAGE", "C", 10, 0), ("POSTIMAGE", "C", 10, 0),
)
IMAGE_POINTER = Struct("<IIH")
ITEM_HEADER = Struct("<HHHH")
DOUBLE = Struct("<d")
ITEM_WIDTHS = {0: 0, 0x02: 4, 0x08: 8, 0x20: 4, 0x80: 2}


@dataclass(frozen=True)
class NativeLogRecord:
    table: str
    record: int
    before: tuple | None
    after: tuple | None


def decode_item(kind, payload, decimals):
    if kind == 0x400:
        return payload.decode("cp437")
    if len(payload) != ITEM_WIDTHS.get(kind):
        raise ValueError(f"Unknown ObjectDB image item or invalid item width ({kind:#x})")
    if kind == 0:
        return None
    if kind == 0x02:
        return int.from_bytes(payload, "little", signed=True)
    if kind == 0x08:
        value, = DOUBLE.unpack(payload)
        if not isfinite(value):
            raise ValueError("Invalid ObjectDB numeric image item")
        return FormattedNumber(str(value), decimals & 0xFF)
    if kind == 0x20:
        value = ClipperDate(int.from_bytes(payload, "little"))
        if value.julian and value.unwrap() is None:
            raise ValueError("Invalid ObjectDB date image item")
        return value
    if payload not in (b"\x00\x00", b"\x01\x00"):
        raise ValueError("Invalid ObjectDB logical image item")
    return payload == b"\x01\x00"


def read_image(raw, stream):
    if raw == b" " * IMAGE_POINTER.size:
        return None
    offset, length, count = IMAGE_POINTER.unpack(raw)
    end = offset + length
    if end > len(stream) or count * ITEM_HEADER.size > length:
        raise ValueError("ObjectDB image lies outside its .ODB file")
    values = []
    for _ in range(count):
        if offset + ITEM_HEADER.size > end:
            raise ValueError("Truncated ObjectDB image item header")
        kind, width, _, decimals = ITEM_HEADER.unpack_from(stream, offset)
        start = offset + ITEM_HEADER.size
        offset = start + width
        if offset > end:
            raise ValueError("Truncated ObjectDB image item value")
        values.append(decode_item(kind, stream[start:offset], decimals))
    if offset != end:
        raise ValueError("ObjectDB image length does not match its values")
    return tuple(values)


def read_native_log(path):
    path = Path(path)
    log = Table.read(path, recover=False)
    if tuple((field.name, field.kind, field.length, field.decimals) for field in log.fields) != LOG_FIELDS:
        raise ValueError(f"Unsupported ObjectDB transaction log: {path}")
    stream = data_path(path.with_suffix(".ODB"), "").read_bytes()
    name, number, before, after = log.fields
    records = []
    for row in log.records:
        if row[0] == ord("*"):
            continue
        table = name.decode(row[name.span]).rstrip()
        recno = number.decode(row[number.span])
        if not table or recno < 1:
            raise ValueError("Invalid ObjectDB transaction log record")
        records.append(NativeLogRecord(table, recno, read_image(row[before.span], stream),
                                       read_image(row[after.span], stream)))
    return records
