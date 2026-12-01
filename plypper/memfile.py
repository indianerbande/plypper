"""Read and write CA-Clipper memory variable files."""

from decimal import Decimal
import math
import re
import struct

from .dates import ClipperDate
from .numeric import FormattedNumber, NUMERIC_TYPES


NAME = re.compile(rb"[A-Z_][A-Z_0-9]{0,9}")
HEADER = 32


def encode_mem(values):
    result = bytearray()
    for name, value in sorted(values.items()):
        key = name[:10].encode("ascii")
        if not NAME.fullmatch(key):
            continue
        decimals = 0
        if isinstance(value, str):
            kind = "C"
            payload = value.encode("cp437") + b"\0"
            length = len(payload)
        elif type(value) is bool:
            kind, length, payload = "L", 1, bytes((value,))
        elif isinstance(value, ClipperDate):
            kind, length, payload = "D", 1, struct.pack("<d", value.julian)
        elif type(value) in NUMERIC_TYPES:
            kind, length, payload = "N", 10, struct.pack("<d", value)
            if isinstance(value, Decimal):
                decimals = min(255, max(0, -value.as_tuple().exponent))
        else:
            continue
        header = bytearray(HEADER)
        header[:len(key)] = key
        header[11] = ord(kind) | 0x80
        struct.pack_into("<H", header, 16, min(65535, length))
        if kind == "C" and length > 65535:
            payload = payload[:65534] + b"\0"
        if kind == "N":
            header[17] = decimals
        result.extend(header + payload)
    return result + b"\x1a"


def decode_mem(data):
    values = {}
    offset = 0
    while offset < len(data) and data[offset] != 0x1a:
        header = data[offset:offset + HEADER]
        if len(header) != HEADER:
            raise ValueError("Truncated MEM variable header")
        name = header[:11].partition(b"\0")[0].upper()
        kind = chr(header[11] & 0x7f)
        if not NAME.fullmatch(name) or kind not in "CNDL":
            raise ValueError("Invalid MEM variable header")
        length = struct.unpack_from("<H", header, 16)[0] if kind == "C" else 1 if kind == "L" else 8
        start = offset + HEADER
        offset = start + length
        payload = data[start:offset]
        if len(payload) != length or not length:
            raise ValueError("Truncated MEM variable data")
        if kind == "C":
            value = payload.removesuffix(b"\0").decode("cp437")
        elif kind == "L":
            value = bool(payload[0])
        else:
            number, = struct.unpack("<d", payload)
            if not math.isfinite(number):
                raise ValueError("Invalid MEM numeric data")
            if kind == "D":
                value = ClipperDate(int(number))
            elif header[17] or not number.is_integer():
                value = FormattedNumber(str(number), header[17])
            else:
                value = int(number)
        values[name.decode("ascii")] = value
    if offset == len(data):
        raise ValueError("Missing MEM end marker")
    return values
