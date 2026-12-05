"""Value records in CA-Clipper FlexFile 3 BLOB stores."""

from decimal import Decimal
import struct

from .dates import ClipperDate
from .memo import FPT_TEXT
from .numeric import FormattedNumber, NUMERIC_TYPES


ARRAY = 0x03EA
NIL = 0x03EE
TRUE = 0x03EF
FALSE = 0x03F0
DATE = 0x03F1
DOUBLE = 0x03F8
INTEGERS = {0x03F2: "b", 0x03F3: "B", 0x03F4: "h", 0x03F5: "H", 0x03F6: "i", 0x03F7: "I"}
ARRAY_INTEGERS = {
    0x01: ("B", 0), 0x02: ("b", 0), 0x03: ("h", 0), 0x04: ("H", 0), 0x05: ("i", 0),
    0x11: ("B", 1), 0x12: ("b", 1), 0x13: ("h", 1), 0x14: ("H", 1), 0x15: ("i", 1),
    0x1C: ("B", 2), 0x1D: ("b", 2), 0x1E: ("h", 2), 0x1F: ("H", 2), 0x20: ("i", 2), 0x21: ("I", 2),
}


def encode_value(value):
    if isinstance(value, str):
        return FPT_TEXT, value.encode("cp437")
    if type(value) is list:
        return ARRAY, encode_array(value, set())
    if value is None:
        return NIL, b""
    if type(value) is bool:
        return (TRUE if value else FALSE), b""
    if type(value) is ClipperDate:
        return DATE, struct.pack("<I", value.julian)
    if type(value) in NUMERIC_TYPES:
        if type(value) is int:
            for kind, code, limit in ((0x03F2, "b", 128), (0x03F4, "h", 32768), (0x03F6, "i", 2147483648)):
                if -limit <= value < limit:
                    return kind, struct.pack("<" + code, value)
        return DOUBLE, struct.pack("<d", value)
    raise ValueError("This value cannot be stored in a BLOB")


def encode_array(values, active):
    if id(values) in active or len(values) > 65535:
        raise ValueError("Invalid FlexFile array")
    active.add(id(values))
    try:
        return struct.pack("<H", len(values)) + b"".join(encode_item(value, active) for value in values)
    finally:
        active.remove(id(values))


def encode_item(value, active):
    if type(value) is list:
        return b"\x0c" + encode_array(value, active)
    kind, payload = encode_value(value)
    if kind == FPT_TEXT:
        if len(payload) > 65535:
            raise ValueError("FlexFile array strings are limited to 65535 bytes")
        return b"\x07" + struct.pack("<H", len(payload)) + payload
    if kind == DOUBLE:
        places = getattr(value, "places", max(0, -Decimal(value).as_tuple().exponent))
        return struct.pack("<BBB", 0x0F, 0, min(places, 255)) + payload
    if kind in (0x03F2, 0x03F4, 0x03F6):
        tag = {0x03F2: 0x12, 0x03F4: 0x13, 0x03F6: 0x15}[kind]
        return bytes((tag,)) + payload + bytes((0 if tag == 0x12 else 10,))
    tag = {NIL: 0, TRUE: 0x19, FALSE: 0x1A, DATE: 0x0E}[kind]
    return bytes((tag,)) + payload


class BlobArrayReader:
    def __init__(self, data):
        self.data = data
        self.offset = 0

    def take(self, length):
        end = self.offset + length
        if end > len(self.data):
            raise ValueError("Truncated FlexFile array")
        value = self.data[self.offset:end]
        self.offset = end
        return value

    def read(self, code):
        format_ = struct.Struct("<" + code)
        return format_.unpack(self.take(format_.size))[0]

    def array(self):
        return [self.item() for _ in range(self.read("H"))]

    def item(self):
        tag = self.read("B")
        if tag in ARRAY_INTEGERS:
            code, extra = ARRAY_INTEGERS[tag]
            value = self.read(code)
            self.take(extra)
            return value
        if tag == 0x07:
            return self.take(self.read("H")).decode("cp437")
        if tag == 0x09:
            return Decimal(str(self.read("d")))
        if tag == 0x0F:
            width, places = self.take(2)
            return FormattedNumber(str(self.read("d")), places, integer_width=width or 10)
        if tag in (0x0A, 0x0E):
            return ClipperDate(self.read("I"))
        if tag == 0x0B:
            return bool(self.read("B"))
        if tag == 0x0C:
            return self.array()
        if tag in (0, 0x18, 0x19, 0x1A):
            return {0: None, 0x18: "", 0x19: True, 0x1A: False}[tag]
        raise ValueError(f"Unsupported FlexFile array item: {tag:#x}")


def decode_value(kind, data):
    if kind == ARRAY:
        return BlobArrayReader(data).array()
    if kind in (0, FPT_TEXT):
        return data.decode("cp437")
    if kind in INTEGERS:
        return struct.unpack("<" + INTEGERS[kind], data)[0]
    if kind == DOUBLE:
        return Decimal(str(struct.unpack("<d", data)[0]))
    if kind == DATE:
        return ClipperDate(struct.unpack("<I", data)[0])
    if kind in (NIL, TRUE, FALSE):
        return {NIL: None, TRUE: True, FALSE: False}[kind]
    raise ValueError(f"Unsupported FlexFile BLOB type: {kind:#x}")
