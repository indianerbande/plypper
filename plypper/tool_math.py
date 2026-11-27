"""Numeric and time functions from Clipper Tools 3."""

from datetime import datetime
from decimal import Decimal
from functools import partial
import math
from secrets import randbits
from time import time_ns
import re

from .numeric import FormattedNumber, NUMERIC_TYPES


def number_bits(value):
    return (int(value, 16) if isinstance(value, str) else int(value)) & 65535


def math_value(operation, *values):
    return Decimal(str(operation(*map(float, values))))


def atan2_clipper(y, x):
    if not x:
        # The Tools return a full-turn complement on the vertical axis.
        return math.copysign(1.5 * math.pi, y) if y else -math.pi
    return math.atan2(y, x)


TRIGONOMETRY = {
    "DTOR": math.radians, "RTOD": math.degrees,
    "SIN": math.sin, "COS": math.cos, "TAN": math.tan, "COT": lambda value: 1 / math.tan(value),
    "ASIN": math.asin, "ACOS": math.acos, "ATAN": math.atan, "ATN2": atan2_clipper,
    "ACOT": lambda value: math.atan2(1, value),
    "LOG10": math.log10, "PI": lambda: math.pi,
}


class Trigonometry:
    def __init__(self):
        self.precision = 16

    def set_precision(self, value=None):
        number = int(value) if type(value) in NUMERIC_TYPES else 16
        self.precision = number if 1 <= number <= 16 else 16
        return ""

    def evaluate(self, name, places, values):
        result = math_value(TRIGONOMETRY[name], *values)
        return FormattedNumber(result, places)


def mantissa(value):
    fraction, _ = math.frexp(float(value))
    return Decimal(str(fraction * 2))


def exponent(value):
    return math.frexp(float(value))[1] - 1 if value else 0


def rotate(value, shift, byte_only=False):
    number = number_bits(value)
    width = 8 if byte_only else 16
    mask = (1 << width) - 1
    shift = int(shift) % width
    low = number & mask
    return (number & ~mask) | ((low << shift | low >> (width - shift)) & mask)


def mirror(value, byte_only=False):
    binary = f"{number_bits(value):016b}"
    if byte_only:
        return int(binary[:8][::-1] + binary[8:][::-1], 2)
    return int(binary[::-1], 2)


def bitmask(position):
    return 1 << (position - 1) if type(position) is int and 1 <= position <= 16 else 0


def apply_bits(value, *positions, clear=False):
    number = number_bits(value)
    for position in positions:
        mask = bitmask(position)
        number = number & ~mask if clear else number | mask
    return number


def time_valid(text):
    if not isinstance(text, str) or re.fullmatch(r"[0-9]{2}(?::[0-9]{2}){0,3}", text) is None:
        return False
    return all(int(part) < ceiling for part, ceiling in zip(text.split(":"), (24, 60, 60, 100)))


def time_to_seconds(text=None):
    if text is None:
        now = datetime.now()
        parts = now.hour, now.minute, now.second, now.microsecond // 10000
    elif time_valid(text):
        values = [int(part) for part in text.split(":")]
        parts = values + [0] * (4 - len(values))
    else:
        return 0
    hours, minutes, seconds, hundredths = parts
    return hours * 3600 + minutes * 60 + seconds + Decimal(hundredths) / 100


def seconds_to_time(seconds, hundredths=False):
    ticks = int(Decimal(seconds) * 100) % (24 * 3600 * 100)
    elapsed, fraction = divmod(ticks, 100)
    hours, remaining = divmod(elapsed, 3600)
    minutes, seconds = divmod(remaining, 60)
    time = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    return time + f":{fraction:02d}" if hundredths else time


def factorial(value=None):
    if type(value) not in NUMERIC_TYPES or int(value) not in range(22):
        return -1
    return math.factorial(int(value))


class ToolsRandom:
    def __init__(self):
        self.seed(100001)

    def seed(self, value):
        self.value = float(value) * 0.0000052841101589

    def next(self, seed=None):
        if type(seed) in NUMERIC_TYPES:
            self.seed(seed if seed > 0 else time_ns() % 1000000)
        self.value = self.value * 997 % 1.0
        return Decimal(str(self.value))

    @staticmethod
    def word(signed=False):
        number = randbits(16)
        return number - 65536 if signed is True and number >= 32768 else number


def finance_values(arguments):
    return all(type(value) in NUMERIC_TYPES and math.isfinite(value) for value in arguments)


def annuity(amount=None, interest=None, terms=None, *, operation):
    if not finance_values((amount, interest, terms)) or not interest or interest <= -1:
        return 0
    amount, interest, terms = map(float, (amount, interest, terms))
    if not terms:
        return 0
    try:
        growth = terms * math.log1p(interest)
        if operation == "future":
            result = amount * math.expm1(growth) / interest
        else:
            present_factor = -math.expm1(-growth) / interest
            result = amount * present_factor if operation == "present" else amount / present_factor
    except (OverflowError, ZeroDivisionError):
        return 0
    return Decimal(str(result)) if math.isfinite(result) else 0


def number_periods(capital=None, installment=None, interest=None):
    if (not finance_values((capital, installment, interest))
            or not interest or interest <= -1 or not installment):
        return 0
    capital, installment, interest = map(float, (capital, installment, interest))
    portion = capital * interest / installment
    if portion >= 1:
        return -1
    return Decimal(str(-math.log1p(-portion) / math.log1p(interest)))


def loan_rate(capital=None, installment=None, terms=None):
    if not finance_values((capital, installment, terms)):
        return 0
    if terms > 1020 or terms <= 0 or capital <= 0 or installment <= 0:
        return -1
    capital, installment, terms = map(float, (capital, installment, terms))
    if installment * terms == capital:
        return 0
    if installment * terms < capital:
        return -1

    low, high = 0.0, installment / capital
    for _ in range(64):
        middle = (low + high) / 2
        value = -installment * math.expm1(-terms * math.log1p(middle)) / middle
        if value > capital:
            low = middle
        else:
            high = middle
    return Decimal(str((low + high) / 2))


NUMBER_TOOLS = {
    "FACT": factorial,
    "FV": partial(annuity, operation="future"),
    "PV": partial(annuity, operation="present"),
    "PAYMENT": partial(annuity, operation="payment"),
    "PERIODS": number_periods,
    "RATE": loan_rate,
    "CEILING": math.ceil, "FLOOR": math.floor, "SIGN": lambda value: (value > 0) - (value < 0),
    "CELSIUS": lambda value: (Decimal(value) - 32) / Decimal("1.8"),
    "FAHRENHEIT": lambda value: Decimal(value) * Decimal("1.8") + 32,
    "MANTISSA": mantissa, "EXPONENT": exponent,
    "NUMLOW": lambda value: number_bits(value) & 255,
    "NUMHIGH": lambda value: number_bits(value) >> 8,
    "NUMROL": rotate, "NUMMIRR": mirror,
    "SETBIT": apply_bits, "CLEARBIT": partial(apply_bits, clear=True),
    "ISBIT": lambda value, position: bool(number_bits(value) & bitmask(position)),
    "ASCIISUM": lambda value: sum(value.encode("cp437")),
    "TIMETOSEC": time_to_seconds, "SECTOTIME": seconds_to_time, "TIMEVALID": time_valid,
}
