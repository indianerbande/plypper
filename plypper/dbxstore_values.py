"""Typed values and string compression in a DBXStore JMS/BIN file."""

from decimal import Decimal
from itertools import groupby
import struct

from .dates import ClipperDate
from .numeric import NUMERIC_TYPES


WORD = struct.Struct("<H")
FLOAT = struct.Struct("<d")


def pack_date(value):
    date = value.dbf_text().strip() or "00000000"
    packed = 0
    for i, digit in enumerate(date):
        packed = (packed << (1 if i == 4 else 4)) | int(digit)
    return packed


def unpack_date(packed):
    digits = []
    for i in range(7, -1, -1):
        width = 1 if i == 4 else 4
        digits.append(packed & ((1 << width) - 1))
        packed >>= width
    text = "".join(str(digit) for digit in reversed(digits))
    return ClipperDate.from_dbf(text.encode("ascii"))


def encode_array(values, active=None):
    if active is None:
        active = set()
    if id(values) in active or len(values) > 65535:
        raise ValueError("Invalid DBXStore array")
    active.add(id(values))
    try:
        return b"A" + WORD.pack(len(values)) + b"".join(encode_item(item, active) for item in values)
    finally:
        active.remove(id(values))


def encode_item(value, active):
    if type(value) is list:
        return encode_array(value, active)
    if isinstance(value, str):
        data = value.encode("cp437")
        if len(data) > 65535:
            raise ValueError("DBXStore array string exceeds 65535 bytes")
        return b"C" + WORD.pack(len(data)) + data
    if value is None:
        return b"U"
    if type(value) is bool:
        return b"T" if value else b"F"
    if type(value) is ClipperDate:
        return b"D" + struct.pack("<I", pack_date(value))
    if type(value) is int and -32768 <= value <= 32767:
        return (b"M" if value < 0 else b"P") + WORD.pack(value & 0xFFFF)
    if type(value) in NUMERIC_TYPES:
        return b"N" + FLOAT.pack(value)
    raise ValueError("Unsupported DBXStore value")


class ArrayReader:
    def __init__(self, data):
        self.data = data
        self.offset = 0

    def take(self, size):
        end = self.offset + size
        if end > len(self.data):
            raise ValueError("Truncated DBXStore array")
        data = self.data[self.offset:end]
        self.offset = end
        return data

    def item(self):
        tag = self.take(1)
        if tag == b"A":
            return [self.item() for _ in range(WORD.unpack(self.take(2))[0])]
        if tag == b"C":
            return self.take(WORD.unpack(self.take(2))[0]).decode("cp437")
        if tag in (b"P", b"M"):
            number = WORD.unpack(self.take(2))[0]
            return number - 65536 if tag == b"M" else number
        if tag == b"L":
            return struct.unpack("<i", self.take(4))[0]
        if tag == b"N":
            return Decimal(str(FLOAT.unpack(self.take(8))[0]))
        if tag == b"D":
            return unpack_date(struct.unpack("<I", self.take(4))[0])
        if tag in (b"T", b"F", b"U"):
            return {b"T": True, b"F": False, b"U": None}[tag]
        raise ValueError(f"Unknown DBXStore array type: {tag!r}")


def decode_array(data):
    reader = ArrayReader(data)
    result = reader.item()
    if type(result) is not list or reader.offset != len(data):
        raise ValueError("Invalid DBXStore array")
    return result


def compress(data):
    packed = bytearray(WORD.pack(len(data)))
    # The two interleaved byte streams are encoded separately on disk.
    for stream in (data[::2], data[1::2]):
        for value, run in groupby(stream):
            count = sum(1 for _ in run)
            if value and count <= 2:
                packed.extend(bytes((value,)) * count)
                continue
            while count:
                length = min(count, 255)
                packed.extend((length, 0, value))
                count -= length
            if len(packed) >= len(data):
                return data
    return bytes(packed) if len(packed) < len(data) else data


def decompress(data):
    if len(data) < 2:
        raise ValueError("Missing DBXStore compressed length")
    size = WORD.unpack_from(data)[0]
    result = bytearray(size)
    cursor = 2
    for start in range(2):
        end = start
        while end < size:
            if cursor >= len(data):
                raise ValueError("Truncated DBXStore compression run")
            value = data[cursor]
            cursor += 1
            if cursor < len(data) and data[cursor] == 0:
                if not value or cursor + 1 >= len(data):
                    raise ValueError("Invalid DBXStore compression run")
                next_end = end + value * 2
                if next_end > size + 1:
                    raise ValueError("DBXStore compression run exceeds its string")
                result[end:next_end:2] = bytes((data[cursor + 1],)) * value
                cursor += 2
                end = next_end
            else:
                result[end] = value
                end += 2
    if cursor != len(data):
        raise ValueError("Trailing DBXStore compression data")
    return bytes(result)
