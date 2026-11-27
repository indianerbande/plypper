"""Clipper dates, date formatting, and calendar functions."""

from calendar import isleap, monthrange
from dataclasses import dataclass
from datetime import date
from functools import partial
import re

from .numeric import NUMERIC_TYPES


JULIAN_OFFSET = 1721425


@dataclass(frozen=True, order=True)
class ClipperDate:
    julian: int

    @classmethod
    def from_date(cls, day):
        return cls(day.toordinal() + JULIAN_OFFSET)

    @classmethod
    def from_parts(cls, year, month, day):
        try:
            return cls.from_date(date(year, month, day))
        except ValueError:
            return EMPTY_DATE

    @classmethod
    def from_dbf(cls, raw):
        if len(raw) != 8 or not raw.isdigit():
            return EMPTY_DATE
        return cls.from_parts(int(raw[:4]), int(raw[4:6]), int(raw[6:]))

    def unwrap(self):
        ordinal = self.julian - JULIAN_OFFSET
        return date.fromordinal(ordinal) if 1 <= ordinal <= date.max.toordinal() else None

    def dbf_text(self):
        day = self.unwrap()
        if day is not None:
            return day.isoformat().replace("-", "")
        return "00000000" if self.julian else " " * 8

    def offset(self, days):
        return ClipperDate(self.julian + int(days))


EMPTY_DATE = ClipperDate(0)
DATE_FORMATS = {
    "AMERICAN": "mm/dd/yy", "ANSI": "yy.mm.dd", "BRITISH": "dd/mm/yy",
    "FRENCH": "dd/mm/yy", "GERMAN": "dd.mm.yy", "ITALIAN": "dd-mm-yy",
    "JAPAN": "yy/mm/dd", "USA": "mm-dd-yy",
}
DATE_PARTS = re.compile(r"([dmy])\1*", re.IGNORECASE)
MONTHS = ("January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December")
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
DAYS_SUNDAY_FIRST = DAYS[-1:] + DAYS[:-1]


def today():
    return ClipperDate.from_date(date.today())


class DateSettings:
    def __init__(self):
        self.format = DATE_FORMATS["AMERICAN"]
        self.century = False
        self.epoch = 1900

    def set_format(self, pattern):
        if not isinstance(pattern, str) or len(pattern) > 12:
            raise ValueError("SET DATE FORMAT requires a pattern up to 12 characters")
        self.format = pattern
        self.century = any(match[1].lower() == "y" and len(match[0]) == 4
                           for match in DATE_PARTS.finditer(pattern))

    def set_style(self, style):
        name = style.upper()
        if name not in DATE_FORMATS:
            name = next((item for item in DATE_FORMATS if len(name) >= 4 and item.startswith(name)), name)
        if name not in DATE_FORMATS:
            raise ValueError(f"Unknown SET DATE style: {style}")
        self.format = DATE_FORMATS[name]
        if self.century:
            self.format = self.format.replace("yy", "yyyy")

    def set_century(self, century):
        if century != self.century:
            self.format = re.sub("y+", "yyyy" if century else "yy", self.format, flags=re.IGNORECASE).upper()
        self.century = century

    def set_epoch(self, epoch):
        if type(epoch) is not int or not 1 <= epoch <= 9999:
            raise ValueError(f"Invalid SET EPOCH year: {epoch}")
        self.epoch = epoch

    def parse(self, value):
        parts = list(DATE_PARTS.finditer(self.format))
        digits = re.findall(r"[0-9]+", value)
        if len(digits) == 1 and len(parts) == 3 and len(digits[0]) == sum(len(part[0]) for part in parts):
            source, digits = digits[0], []
            for part in parts:
                width = len(part[0])
                digits.append(source[:width])
                source = source[width:]
        if len(parts) != 3 or len(digits) != 3:
            return EMPTY_DATE
        items = {part[1].lower(): int(value) for part, value in zip(parts, digits)}
        if items.keys() != {"d", "m", "y"}:
            return EMPTY_DATE
        year = items["y"]
        if year < 100:
            year += self.epoch // 100 * 100
            if year < self.epoch:
                year += 100
        return ClipperDate.from_parts(year, items["m"], items["d"])

    def render(self, value):
        day = value.unwrap()
        values = {"d": day.day, "m": day.month, "y": day.year} if day else None

        def render_part(match):
            width = len(match[0])
            if values is None:
                return " " * width
            number = values[match[1].lower()]
            return str(number).zfill(width)[-width:]

        return DATE_PARTS.sub(render_part, self.format)

    def render_named_month(self, value, *, month_first, dotted=False):
        day = value.unwrap() if isinstance(value, ClipperDate) else None
        if day is None:
            return ""
        month = MONTHS[day.month - 1]
        year = f"{day.year:04d}" if self.century else f"{day.year % 100:02d}"
        if month_first:
            return f"{month} {day.day}, {year}"
        separator = ". " if dotted is True else " "
        return f"{day.day}{separator}{month} {year}"


def date_part(value, part):
    day = value.unwrap()
    return getattr(day, part) if day else 0


def weekday(value):
    day = value.unwrap()
    return (day.weekday() + 1) % 7 + 1 if day else 0


def date_name(value, *, month):
    day = value.unwrap()
    if day is None:
        return ""
    return MONTHS[day.month - 1] if month else DAYS[day.weekday()]


def number_to_date_name(value=None, *, names):
    number = int(value) & 0xFFFF if type(value) in NUMERIC_TYPES else 0
    return names[number - 1] if 1 <= number <= len(names) else ""


def date_name_to_number(value=None, *, names):
    if not isinstance(value, str) or not value:
        return 0
    prefix = value.upper()
    for number in range(len(names), 0, -1):
        if names[number - 1].upper().startswith(prefix):
            return number
    return 0


def calendar_date(value):
    return date.today() if value is None else value.unwrap()


def calendar_number(value=None, *, compute):
    day = calendar_date(value)
    return compute(day) if day else 0


def add_month(value=None, months=None):
    if value is not None and not isinstance(value, ClipperDate) and months is None:
        value, months = None, value
    day = calendar_date(value)
    if day is None:
        return EMPTY_DATE
    year, month = divmod(day.year * 12 + day.month - 1 + int(months or 0), 12)
    month += 1
    return ClipperDate.from_parts(year, month, min(day.day, monthrange(year, month)[1]))


def period_boundary(value=None, *, months, end):
    day = calendar_date(value)
    if day is None:
        return EMPTY_DATE
    month = (day.month - 1) // months * months + 1
    if end:
        month += months - 1
    return ClipperDate.from_parts(day.year, month, monthrange(day.year, month)[1] if end else 1)


def last_day_of_month(value=None):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        month = int(value)
        return monthrange(date.today().year, month)[1] if 1 <= month <= 12 else 0
    return calendar_number(value, compute=lambda day: monthrange(day.year, day.month)[1])


def week_of_month(day):
    first = day.replace(day=1)
    return (day.day - 1 + (first.weekday() + 1) % 7) // 7 + 1


DATE_TOOLS = {
    "ADDMONTH": add_month,
    "NTOCDOW": partial(number_to_date_name, names=DAYS_SUNDAY_FIRST),
    "NTOCMONTH": partial(number_to_date_name, names=MONTHS),
    "CTODOW": partial(date_name_to_number, names=DAYS_SUNDAY_FIRST),
    "CTOMONTH": partial(date_name_to_number, names=MONTHS),
    "BOM": partial(period_boundary, months=1, end=False), "EOM": partial(period_boundary, months=1, end=True),
    "BOQ": partial(period_boundary, months=3, end=False), "EOQ": partial(period_boundary, months=3, end=True),
    "BOY": partial(period_boundary, months=12, end=False), "EOY": partial(period_boundary, months=12, end=True),
    "LASTDAYOM": last_day_of_month,
    "DOY": partial(calendar_number, compute=lambda day: day.timetuple().tm_yday),
    "QUARTER": partial(calendar_number, compute=lambda day: (day.month - 1) // 3 + 1),
    "ISLEAP": lambda value=None: bool(calendar_number(value, compute=lambda day: isleap(day.year))),
    "WEEK": partial(calendar_number, compute=lambda day: day.isocalendar().week),
    "WOM": partial(calendar_number, compute=week_of_month),
}
