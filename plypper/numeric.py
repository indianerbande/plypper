"""Clipper numeric values that carry their default display precision."""

from decimal import Decimal, ROUND_HALF_UP
import re


class FormattedNumber(Decimal):
    def __new__(cls, value, places, integer_width=10):
        number = super().__new__(cls, value)
        number.places = places
        number.integer_width = integer_width
        return number


NUMERIC_TYPES = (int, Decimal, FormattedNumber)
NUMERIC_PREFIX = re.compile(r"^\s*([+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+))")


def parse_number(text):
    match = NUMERIC_PREFIX.match(text)
    whole, dot, fraction = text.partition(".")
    return FormattedNumber(match[1] if match is not None else 0, len(fraction) if dot else 0,
                           integer_width=max(1, len(whole)))


def rounded_number(number, places):
    rounded = Decimal(number).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    return rounded.copy_abs() if rounded.is_zero() else rounded


def number_text(number, width=None, places=None, *, pad=" "):
    if places is None:
        if width is not None:
            places = 0
        elif type(number) is FormattedNumber:
            places = number.places
        elif isinstance(number, Decimal):
            places = max(0, -number.as_tuple().exponent)
        else:
            places = 0
    places = max(0, int(places))
    if width is None:
        width = getattr(number, "integer_width", 10) + (places + 1 if places else 0)
    width = int(width)
    text = format(rounded_number(number, places), "f")
    if len(text) > width:
        return "*" * width
    return text.zfill(width) if pad == "0" else text.rjust(width)


def picture_number(number, picture):
    if re.fullmatch(r"9+(?:,9+)*(?:\.9+)?", picture) is None:
        raise ValueError(f"Unsupported numeric PICTURE: {picture}")
    integer_mask, separator, decimals = picture.partition(".")
    if isinstance(number, Decimal):
        number = Decimal.from_float(float(number))
    text = format(rounded_number(number, len(decimals)), "f")
    integer, _, fraction = text.partition(".")
    chars = list(integer)
    output = []
    for marker in reversed(integer_mask):
        if marker == "," and chars and chars[-1] != "-":
            output.append(",")
        else:
            output.append(chars.pop() if chars else " ")
    if chars:
        return "*" * len(picture)
    return "".join(reversed(output)) + separator + fraction
