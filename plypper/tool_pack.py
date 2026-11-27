"""Byte formats used by CA-Clipper Tools CHARPACK and CHARUNPACK."""

from collections import Counter
from itertools import groupby

from .numeric import NUMERIC_TYPES


OEM = "cp437"
RUN_MARKER = b"\x9e\x9e"
DICTIONARY_MARKER = b"\xee\xee"
SMALL_CODES = ((0, 1), (1, 1))
MEDIUM_CODES = tuple((code, 2) for code in range(4))

# Each group gives the first code, the number of symbols and the code width.
# Codes are written most significant bit first.
SHORT_GROUPS = ((0b000, 4, 3), (0b1000, 4, 4), (0b11000, 8, 5))
LONG_GROUPS = (
    (0b0000, 4, 4), (0b01000, 4, 5), (0b011000, 8, 6),
    (0b1000000, 16, 7), (0b10100000, 32, 8), (0b110000000, 64, 9),
    (0b1110000000, 128, 10),
)
SHORT_CODES = tuple((first + index, width) for first, count, width in SHORT_GROUPS for index in range(count))
LONG_CODES = tuple((first + index, width) for first, count, width in LONG_GROUPS for index in range(count))


def dictionary_codes(size):
    if size <= 2:
        return SMALL_CODES
    if size <= 4:
        return MEDIUM_CODES
    if size <= 16:
        return SHORT_CODES
    return LONG_CODES


def pack_runs(data):
    packed = bytearray(RUN_MARKER)
    literals = bytearray()
    for byte, group in groupby(data):
        count = sum(1 for _ in group)
        while count >= 3:
            length = min(count, 255)
            packed.append(len(literals))
            packed.extend(literals)
            literals.clear()
            packed.extend((length, byte))
            count -= length
        for _ in range(count):
            literals.append(byte)
            if len(literals) == 255:
                packed.append(255)
                packed.extend(literals)
                literals.clear()
    if literals:
        packed.append(len(literals))
        packed.extend(literals)
    return packed


def unpack_runs(data):
    unpacked = bytearray()
    offset = len(RUN_MARKER)
    while offset < len(data):
        count = data[offset]
        end = offset + 1 + count
        if end > len(data):
            raise ValueError("truncated run-length literals")
        unpacked.extend(data[offset + 1:end])
        offset = end
        if count < 255 and offset < len(data):
            count, byte = data[offset:offset + 2]
            unpacked.extend(bytes((byte,)) * count)
            offset += 2
    return unpacked


def pack_dictionary(data):
    if not 9 <= len(data) <= 65535:
        return data
    counts = Counter(data)
    if len(counts) == 256:
        return data
    # The original compares the low byte of a frequency first, then the high byte.
    alphabet = sorted(counts, key=lambda byte: (counts[byte] & 255, counts[byte] >> 8, byte), reverse=True)
    if len(alphabet) == 1:
        alphabet.append(alphabet[0] - 1 if alphabet[0] else 1)
    size = len(alphabet)
    codes = dict(zip(alphabet, dictionary_codes(size)))
    prefix_width = (size > 2) + (size > 4) + (size > 16)
    packed = bytearray(DICTIONARY_MARKER)
    packed.append(size)
    packed.extend(alphabet)
    packed.extend(len(data).to_bytes(2, "little"))
    bits = pending = 0
    for byte in data:
        code, width = codes[byte]
        bits = (bits << width) | code
        prefix_end = pending + prefix_width
        pending += width
        while pending >= 8:
            pending -= 8
            packed.append(bits >> pending)
            # Clipper checks the limit only when a byte fills during the
            # suffix of a code. Prefix bytes and the final padding bypass it.
            if prefix_end < 8 and len(packed) >= len(data) - 1:
                return data
            bits &= (1 << pending) - 1
            prefix_end -= 8
    if pending:
        packed.append(bits << (8 - pending))
    return packed


def unpack_dictionary(data):
    size = data[2]
    end = 3 + size
    if size < 2 or len(data) < end + 2:
        raise ValueError("truncated dictionary header")
    expected = int.from_bytes(data[end:end + 2], "little")
    if not expected:
        return b""
    codes = dict(zip(dictionary_codes(size), data[3:end]))
    unpacked = bytearray()
    code = width = 0
    for byte in data[end + 2:]:
        for shift in range(7, -1, -1):
            code = (code << 1) | ((byte >> shift) & 1)
            width += 1
            symbol = codes.get((code, width))
            if symbol is not None:
                unpacked.append(symbol)
                if len(unpacked) == expected:
                    return unpacked
                code = width = 0
            elif width == 10:
                raise ValueError("invalid dictionary code")
    raise ValueError("truncated dictionary contents")


def char_pack(text="", method=None):
    if not isinstance(text, str):
        return ""
    data = text.encode(OEM)
    dictionary = type(method) in NUMERIC_TYPES and (int(method) & 65535)
    if dictionary:
        return pack_dictionary(data).decode(OEM)
    if data.startswith(RUN_MARKER):
        return text
    packed = pack_runs(data)
    return packed.decode(OEM) if len(packed) < len(data) else text


def char_unpack(text=""):
    if not isinstance(text, str):
        return ""
    data = text.encode(OEM)
    try:
        if data.startswith(RUN_MARKER):
            return unpack_runs(data).decode(OEM)
        if data.startswith(DICTIONARY_MARKER) and len(data) > 2:
            return unpack_dictionary(data).decode(OEM)
    except ValueError:
        pass
    return text
