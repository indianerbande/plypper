"""Minute counts and fixed-width DIO dates from the Clipper extension."""

from datetime import datetime, timedelta
import re

from .dates import ClipperDate


EPOCH = datetime(1900, 1, 1)


def q_date(q):
    return datetime(int(q[:4]), int(q[4:6]), int(q[6:8]), int(q[8:10]), int(q[10:12]))


def q_number(q):
    elapsed = q_date(q) - EPOCH
    return elapsed.days * 1440 + elapsed.seconds // 60


def number_q(value):
    return (EPOCH + timedelta(minutes=int(value))).strftime("%Y%m%d%H%M")


def q_r(q):
    return f"{q[6:8]}.{q[4:6]}.{q[2:4]} {q[8:10]}:{q[10:12]}"


def r_q(r):
    return "19" + r[6:8] + r[3:5] + r[:2] + r[9:11] + r[12:14]


def valid_r(r):
    if not isinstance(r, str) or not re.match(r"[0-9]{2}\.[0-9]{2}\.[0-9]{2} [0-9]{2}:[0-9]{2}", r):
        return False
    try:
        q_date(r_q(r))
    except ValueError:
        return False
    return True


def number_p(value):
    # The DOS extension emits digit bytes with a bitwise OR, even on overflow.
    remaining = int(value)
    digits = []
    for base in (60, 24, 100):
        quotient = abs(remaining) // base * (-1 if remaining < 0 else 1)
        pair = remaining - quotient * base
        remaining = quotient
        tens = abs(pair) // 10 * (-1 if pair < 0 else 1)
        digits.append(bytes(((48 | tens) & 255, (48 | (pair - tens * 10)) & 255)).decode("cp437"))
    return bytes(((48 | remaining) & 255,)).decode("cp437") + digits[2] + "D" + digits[1] + ":" + digits[0]


def p_number(text):
    digits = [c & 15 for c in text.encode("cp437").ljust(9, b"\0")]
    days = digits[0] * 100 + digits[1] * 10 + digits[2]
    return (days * 24 + digits[4] * 10 + digits[5]) * 60 + digits[7] * 10 + digits[8]


DIO_DATE_FUNCTIONS = {
    "QTOD": lambda vm, q: ClipperDate.from_dbf(q[:8]),
    "QTOR": lambda vm, q: q_r(q), "RTOQ": lambda vm, r: r_q(r), "ISR": lambda vm, r: valid_r(r),
    "NTOP": lambda vm, n: number_p(n), "PTON": lambda vm, p: p_number(p),
    "ISP": lambda vm, p: isinstance(p, str) and bool(re.match(r"[0-9]{3}D(?:[01][0-9]|2[0-3]):[0-5][0-9]", p)),
    "NTOQ": lambda vm, n: number_q(n), "QTON": lambda vm, q: q_number(q),
    "ADDQ": lambda vm, q, n: number_q(q_number(q) + n),
    "DIFFQ": lambda vm, q, other: q_number(q) - q_number(other),
}
