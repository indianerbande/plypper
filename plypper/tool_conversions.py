"""String, bit and clock conversions from Clipper Tools 3."""

from datetime import datetime, timedelta
from decimal import Decimal
import re
from sys import float_info
from time import monotonic_ns

from .dates import ClipperDate, EMPTY_DATE
from .numeric import NUMERIC_TYPES
from .tool_math import time_to_seconds, time_valid


def integer_value(value, wide, signed):
    if isinstance(value, str):
        digits = re.match(r"[0-9a-fA-F]+", value.lstrip())
        value = int(digits[0], 16) if digits else 0
    if type(value) not in NUMERIC_TYPES:
        return 0
    modulus = 1 << (32 if wide is True else 16)
    number = int(value) % modulus
    return number - modulus if signed and number >= modulus // 2 else number


def lines(value):
    return value.replace("\r\n", "\n").split("\n") if isinstance(value, str) and value else ()


def num_line(value=None, width=None):
    columns = int(width) if type(width) in NUMERIC_TYPES and int(width) > 0 else 80
    return sum(1 + len(line) // columns for line in lines(value))


def zero_bits(value, *, insert):
    if not isinstance(value, str):
        return ""
    output = bytearray()
    ones = bits = current = 0

    def append(bit):
        nonlocal bits, current
        current = (current << 1) | bit
        bits += 1
        if bits == 8:
            output.append(current)
            bits = current = 0

    for octet in value.encode("cp437"):
        for shift in range(7, -1, -1):
            bit = (octet >> shift) & 1
            if not insert and ones == 5:
                ones = 0
                continue
            append(bit)
            ones = ones + 1 if bit else 0
            if insert and ones == 5:
                append(0)
                ones = 0
    if insert and bits:
        output.append(current << (8 - bits))
    return output.decode("cp437")


def rotate_right(word, distance):
    shift = distance % 16
    return ((word >> shift) | (word << (16 - shift))) & 0xffff


def crypt(text=None, password=None):
    if not isinstance(text, str):
        return ""
    if not isinstance(password, str) or len(password) < 2:
        return text
    key = password.encode("cp437")
    state = int.from_bytes(key[:2], "little") ^ len(key)
    mask = 0xaaaa
    data = bytearray(text.encode("cp437"))
    for index, octet in enumerate(data):
        folded = state ^ (state >> 8)
        state = ((rotate_right(folded, folded & 255) ^ mask) + 16) & 0xffff
        for distance in range((state & 30) + 1, 0, -2):
            mask = rotate_right(mask, distance + 8) ^ 255
            mask = rotate_right(mask, 15) ^ 0xaaaa
            low = mask & 255
            mask = (mask & 0xff00) | ((low << 1) & 255) | (low >> 7)
        data[index] = octet ^ key[index % len(key)] ^ (mask & 255)
    return data.decode("cp437")


def com_crc(text=None, start=0, polynomial=None):
    crc = int(start) & 0xffff if type(start) in NUMERIC_TYPES else 0
    poly = int(polynomial) & 0xffffffff if type(polynomial) in NUMERIC_TYPES else 0x11021
    if not poly:
        return crc
    # CT always feeds bytes into the high byte of a 16-bit register,
    # including when the supplied polynomial has degree less than 16.
    feedback = 1 << min(16, poly.bit_length() - 1)
    for octet in text.encode("cp437") if isinstance(text, str) else ():
        crc ^= octet << 8
        for _ in range(8):
            shifted = crc << 1
            crc = (shifted ^ (poly if shifted & feedback else 0)) & 0xffff
    return crc


class DosClock:
    def __init__(self):
        self.offset = timedelta()
        self.tick_start = None
        self.saved_ticks = 0

    def ticks(self):
        if self.tick_start is None:
            return self.saved_ticks
        # The accelerated DOS timer divides the PC's 1.193182 MHz clock by 512.
        return (monotonic_ns() - self.tick_start) * 1193182 // 512000000000

    def set_ticks(self, enabled=False):
        if enabled is True:
            self.tick_start = monotonic_ns()
        else:
            self.saved_ticks = self.ticks()
            self.tick_start = None
        return enabled is True

    def now(self):
        return datetime.now() + self.offset

    def time_seconds(self, text):
        if text is not None:
            return time_to_seconds(text)
        now = self.now()
        return now.hour * 3600 + now.minute * 60 + now.second + Decimal(now.microsecond // 10000) / 100

    def date(self):
        return ClipperDate.from_date(self.now().date())

    def set_date(self, value=None, cmos=False):
        day = value.unwrap() if isinstance(value, ClipperDate) else None
        if day is None or day.year < 1980:
            return False
        self.offset += day - self.now().date()
        return True

    def set_time(self, value=None, cmos=False):
        if not time_valid(value):
            return False
        parts = [int(field) for field in value.split(":")]
        h, m, s, fraction = (parts + [0] * 4)[:4]
        now = self.now()
        self.offset += now.replace(hour=h, minute=m, second=s, microsecond=fraction * 10000) - now
        return True


CONVERSIONS = {
    "CRYPT": crypt, "COM_CRC": com_crc,
    "INTNEG": lambda value=None, wide=False: integer_value(value, wide, True),
    "INTPOS": lambda value=None, wide=False: integer_value(value, wide, False),
    "INFINITY": lambda: Decimal.from_float(float_info.max),
    "NUMLINE": num_line,
    "MAXLINE": lambda value=None: max(map(len, lines(value)), default=0),
    "ZEROINSERT": lambda value=None: zero_bits(value, insert=True),
    "ZEROREMOVE": lambda value=None: zero_bits(value, insert=False),
    "STOD": lambda text=None: ClipperDate.from_dbf(text[:8]) if isinstance(text, str) else EMPTY_DATE,
}
