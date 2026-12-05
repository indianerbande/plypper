"""CA-Clipper EXTEND.LIB scalar, time, text and keyboard functions."""

from decimal import Decimal
from functools import partial

from .dates import ClipperDate
from .memo_positions import column_position, line_position, position_coordinates
from .memoedit import HARD_BREAK, SOFT_BREAK
from .numeric import NUMERIC_TYPES, number_text, parse_number
from .tool_system import get_environment


SOUNDEX_DIGITS = {
    letter: str(code)
    for code, letters in enumerate(("", "BFPV", "CGJKQSXZ", "DT", "L", "MN", "R"))
    for letter in letters
}
READKEY_EXITS = {5: 4, 24: 5, 18: 6, 3: 7, 27: 12, 23: 14, 13: 15, 31: 34, 30: 35}


def ampm(vm, value):
    hour = parse_number(value)
    suffix = " pm" if 12 <= hour < 24 or hour > 24 else " am"
    if hour in (0, 24):
        value = "12" + value[2:]
    elif hour > 12:
        value = number_text(hour - 12, 2) + value[2:]
    return value + suffix


def seconds(value):
    return sum(parse_number(value[start:]) * factor for start, factor in ((0, 3600), (3, 60), (6, 1)))


def tstring(value):
    remainder = Decimal(value) % 86400
    if remainder < 0:
        remainder += 86400
    hours, remainder = divmod(int(remainder), 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02}:{minutes:02}:{secs:02}"


def elapsed(vm, start, end):
    return tstring(seconds(end) - seconds(start) + (86400 if end < start else 0))


def modulo(vm, number, divisor):
    remainder = vm.apply_binary("MODULO", number, divisor)
    if type(remainder) in NUMERIC_TYPES and remainder * divisor < 0:
        return remainder + divisor
    return remainder


def len_num(vm, value):
    text = vm.str(value).lstrip(" ")
    if text.startswith("*"):
        places = getattr(value, "places", max(0, -Decimal(value).as_tuple().exponent))
        text = number_text(value, 20, places).lstrip(" ")
    return len(text)


def pad(vm, value=None, length=0, fill=" ", *, align):
    if isinstance(value, str):
        text = value
    elif type(value) in NUMERIC_TYPES:
        text = vm.str(value).lstrip(" ")
    elif isinstance(value, ClipperDate):
        text = vm.dates.render(value)
    else:
        return ""
    width = max(0, min(65535, int(length)))
    text = text[:width]
    diff = width - len(text)
    char = (fill[:1] or "\x00") if isinstance(fill, str) else " "
    left = diff if align == "left" else diff // 2 if align == "center" else 0
    return char * left + text + char * (diff - left)


def soundex(vm, text=None):
    if not isinstance(text, str):
        return "0000"
    letters = (char.upper() for char in text if char.isascii() and char.isalpha())
    first = next(letters, "")
    digits = [first]
    previous = SOUNDEX_DIGITS.get(first)
    for letter in letters:
        code = SOUNDEX_DIGITS.get(letter)
        if code is not None and code != previous:
            digits.append(code)
            if len(digits) == 4:
                break
        previous = code
    return "".join(digits).ljust(4, "0")


def memo_tran(vm, text, hard=";", soft=" "):
    hard = hard if isinstance(hard, str) else ";"
    soft = soft if isinstance(soft, str) else " "
    return (text.replace(HARD_BREAK, hard[:1] or "\x00")
                .replace(SOFT_BREAK, soft[:1] or "\x00"))


def memo_line(vm, text="", width=79, line=1, tab=4, wrap=True):
    width = int(width) if type(width) in NUMERIC_TYPES else 79
    line = int(line) if type(line) in NUMERIC_TYPES else 1
    if not 1 <= width <= 254 or line < 1:
        return ""
    tab = max(1, min(width, int(tab) if type(tab) in NUMERIC_TYPES else 4))
    paragraphs = text.replace(SOFT_BREAK, "").split(HARD_BREAK)
    if paragraphs[-1]:
        paragraphs.append("")
    for paragraph in paragraphs:
        remaining = paragraph.expandtabs(tab)
        while len(remaining) > width:
            boundary = remaining.rfind(" ", 1, width + 1) if wrap else -1
            if line == 1:
                return remaining[:boundary if boundary >= 0 else width].ljust(width)
            remaining = remaining[boundary + 1 if boundary >= 0 else width:]
            line -= 1
        if line == 1:
            return remaining.ljust(width)
        line -= 1
    return ""


def read_key(vm):
    key = vm.last_key()
    result = READKEY_EXITS.get(key, 15 if key >= 32 else 0)
    return result + (256 if result and vm.updated() else 0)


def ascii_case(vm, text=None, *, first, last):
    return isinstance(text, str) and bool(text) and first <= text[0] <= last


def default_path(vm):
    path = vm.work_areas.paths.default.replace("/", "\\")
    return path if not path or path.endswith("\\") else path + "\\"


def array_directory(vm, mask=None, names=None, sizes=None, dates=None, times=None, attributes=None):
    mask = mask if isinstance(mask, str) and mask else "*.*"
    if not any(char in mask for char in "\\/:"):
        paths = vm.work_areas.paths
        mask = str(paths.native(paths.default) / mask)
    entries = vm.file_search.directory(mask, "DHS" if isinstance(attributes, list) else "")
    for column, target in enumerate((names, sizes, dates, times, attributes)):
        if isinstance(target, list):
            for index, row in enumerate(entries[:len(target)]):
                target[index] = row[column]
    return len(entries)


EXTEND_FUNCTIONS = {
    "ADIR": array_directory,
    "AMPM": ampm,
    "DAYS": lambda vm, value: int(Decimal(value) / 86400),
    "SECS": lambda vm, value: seconds(value),
    "TSTRING": lambda vm, value: tstring(value),
    "ELAPTIME": elapsed,
    "LENNUM": len_num,
    "FKMAX": lambda vm: 40,
    "FKLABEL": lambda vm, key: "F" + vm.str(key).lstrip(" ") if 0 < key <= 40 else "",
    "GETE": lambda vm, name=None: get_environment(name),
    "DEFPATH": default_path,
    "MAKEDIR": lambda vm, name: -vm.directories.make(name),
    "HARDCR": lambda vm, text: text.replace(SOFT_BREAK, HARD_BREAK),
    "MEMOTRAN": memo_tran,
    "MEMOLINE": memo_line,
    "MLPOS": line_position,
    "MLCTOPOS": column_position,
    "MPOSTOLC": position_coordinates,
    "ISLOWER": partial(ascii_case, first="a", last="z"),
    "ISUPPER": partial(ascii_case, first="A", last="Z"),
    "MOD": modulo,
    "PAD": partial(pad, align="right"),
    "PADC": partial(pad, align="center"),
    "PADL": partial(pad, align="left"),
    "PADR": partial(pad, align="right"),
    "RAT": lambda vm, search, text: text.rfind(search) + 1 if search else 0,
    "READKEY": read_key,
    "SOUNDEX": soundex,
}
