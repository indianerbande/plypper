"""SAY picture formatting for values displayed by DBEdit."""

import re

from .dates import ClipperDate, DATE_PARTS
from .forms import upper_char
from .numeric import NUMERIC_TYPES, number_text


DIGIT_SLOTS = "9#$*"
TEXT_SLOTS = "ALNYX9#!"


def picture_text(value, picture, default, dates):
    flags, mask = "", picture
    if picture.startswith("@"):
        flags, _, mask = picture[1:].partition(" ")
        flags = flags.upper()
        mask = mask.lstrip()

    if type(value) in NUMERIC_TYPES:
        if "D" in flags:
            mask = date_mask(dates, "9")
        result = number_picture(value, mask, flags, default)
    elif type(value) is bool:
        if "D" in flags or "E" in flags:
            mask = date_mask(dates, "9")
        result = logical_picture(value, mask, flags)
    elif isinstance(value, ClipperDate):
        result = swap_date_parts(default) if "E" in flags else default
        if "R" in flags:
            for index, char in enumerate(date_mask(dates, "9")):
                if char != "9":
                    result = result[:index] + char + result[index:]
    elif isinstance(value, str):
        if "D" in flags or "E" in flags:
            mask = date_mask(dates, "X")
        result = string_picture(value, mask, flags)
        if "E" in flags:
            result = swap_date_parts(result)
    else:
        result = default

    if "B" in flags:
        result = result.lstrip().ljust(len(result))
    limit = re.search(r"S([0-9]+)", flags)
    return result[:int(limit[1])] if limit and int(limit[1]) else result


def date_mask(dates, placeholder):
    return DATE_PARTS.sub(lambda part: placeholder * len(part[0]), dates.format)


def swap_date_parts(text):
    return text[3:5] + text[2] + text[:2] + text[5:] if len(text) >= 5 else text


def string_picture(value, mask, flags):
    if not mask:
        return "".join(map(upper_char, value)) if "!" in flags else value
    result = []
    source = iter(value)
    for marker in mask:
        if "R" in flags and marker.upper() not in TEXT_SLOTS:
            result.append(marker)
            continue
        char = next(source, None)
        if char is None and "R" not in flags:
            break
        if marker.upper() == "Y":
            result.append("Y" if char and char.upper() in "TY" else "N")
        elif marker.upper() in TEXT_SLOTS:
            char = char or " "
            result.append(upper_char(char) if marker == "!" or "!" in flags else char)
        else:
            result.append(marker)
    return "".join(result)


def logical_picture(value, mask, flags):
    seen = False
    result = []
    for marker in (mask or "L") if "R" in flags else (mask or "L")[:1]:
        if marker.upper() in "LY#":
            result.append(" " if seen else ("YN" if marker.upper() == "Y" else "TF")[not value])
            seen = True
        else:
            result.append(marker)
    if "R" in flags and not seen:
        result.append("T" if value else "F")
    text = "".join(result)
    return " " * len(text) if not value and "Z" in flags else text


def number_picture(value, mask, flags, default):
    debit = value < 0 and "X" in flags
    credit = value > 0 and "C" in flags
    parentheses = value < 0 and ("(" in flags or ")" in flags)
    amount = abs(value) if debit or parentheses else value
    if mask:
        whole, dot, fraction = mask.partition(".")
        integer_slots = sum(char in DIGIT_SLOTS for char in whole)
        decimals = sum(char in DIGIT_SLOTS for char in fraction)
        digits = number_text(amount, integer_slots + bool(dot and decimals) + decimals, decimals)
        integer, _, decimal = digits.partition(".")
        if decimals and not decimal:
            integer, decimal = digits[:integer_slots], digits[-decimals:]
        places = iter(integer)
        formatted = []
        for marker in whole:
            if marker in DIGIT_SLOTS:
                digit = next(places, " ")
                formatted.append(marker if digit == " " and marker in "$*" else digit)
            elif marker == ",":
                prior = formatted[-1] if formatted else " "
                if prior == "-":
                    formatted[-1] = " "
                    formatted.append("-")
                else:
                    formatted.append(marker if prior.isdigit() else prior)
            else:
                formatted.append(marker)
        result = "".join(formatted)
        if dot:
            places = iter(decimal)
            result += dot + "".join(next(places, " ") if char in DIGIT_SLOTS else char for char in fraction)
    else:
        result = default.replace("-", " ", 1) if parentheses or debit else default

    if "E" in flags:
        result = result.translate(str.maketrans(".,", ",."))
    if parentheses:
        stripped = result.lstrip()
        if "(" in flags and len(stripped) < len(result):
            result = "(" + result[1:] + ")"
        else:
            result = " " * max(0, len(result) - len(stripped) - 1) + "(" + stripped + ")"
    if debit or credit:
        result += " DB" if debit else " CR"
    return " " * len(result) if value == 0 and "Z" in flags else result
