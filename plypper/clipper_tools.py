"""Portable string and number functions from CA-Clipper Tools 3."""

from decimal import Decimal
from functools import partial
from itertools import cycle
from math import isfinite
import operator
import re
from secrets import token_bytes
from string import ascii_letters, ascii_lowercase, ascii_uppercase
from struct import Struct

from .tool_video import font_rotate
from .tool_conversions import CONVERSIONS
from .dates import ClipperDate, DATE_TOOLS, EMPTY_DATE
from .numeric import NUMERIC_TYPES
from .storage import data_path
from .tool_math import NUMBER_TOOLS, number_bits
from .tool_pack import char_pack, char_unpack
from .tool_screen import color_to_number, number_to_color


OEM = "cp437"
DEFAULT_SEPARATORS = bytes((32, 0, 9, 10, 13, 26, 138, 141)).decode(OEM) + ",.;:!?/<>()^#&%+-*"
DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
TAB_LINE_BREAKS = "\r\n" + bytes((138, 141)).decode(OEM)
FLOAT64_LE = Struct("<d")
TOKEN_BOOKMARK = Struct("<8sHHHB")


def char_code(value):
    return value.encode(OEM)[0] if value else 0


def char_arg(value, default=" "):
    if isinstance(value, str):
        return value[:1] or default
    if type(value) is int:
        return bytes((value & 255,)).decode(OEM)
    return default


def char_only(allowed, text):
    return "".join(char for char in text if char in allowed)


def char_remove(removed, text):
    return "".join(char for char in text if char not in removed)


def char_mirror(text, keep_spaces=False):
    content = text.rstrip(" ") if keep_spaces else text
    return content[::-1] + text[len(content):]


def char_list(text):
    return "".join(dict.fromkeys(text))


def char_no_list(text=""):
    return char_remove(text, bytes(range(256)).decode(OEM))


def words(text):
    return (text[index:index + 2] for index in range(0, len(text) - 1, 2))


def unique_neighbors(first, second=None, *, size):
    restricted = second is not None
    content = second if restricted else first
    selected = set(first if size == 1 else words(first)) if restricted else None
    result = []
    previous = None
    for position in range(0, len(content), size):
        value = content[position:position + size]
        if value != previous or (selected is not None and value not in selected):
            result.append(value)
        previous = value
    return "".join(result)


def char_replace(search, text, replacements, one_pass=False):
    if not replacements:
        return text
    mapping = [(char, replacements[min(pos, len(replacements) - 1)]) for pos, char in enumerate(search)]
    if one_pass:
        return text.translate(str.maketrans(dict(reversed(mapping))))
    for old, new in mapping:
        text = text.replace(old, new)
    return text


def char_mix(text, other=" "):
    return "".join(left + right for left, right in zip(text, cycle(other))) if other else text


def char_swap(text):
    return "".join(pair[::-1] for pair in words(text)) + (text[-1:] if len(text) % 2 else "")


def char_sort(text, size=1, compare=None, ignore=0, key_start=0, length=None, descending=False):
    size = 1 if size is None else size
    ignore, key_start = ignore or 0, key_start or 0
    compare = size if compare is None else compare
    length = len(text) - ignore if length is None else length
    if (not 0 < compare <= size or not 0 <= key_start <= size - compare
            or not 0 <= ignore <= len(text) or not 0 <= length <= len(text) - ignore):
        return ""
    end = ignore + length // size * size
    parts = [text[start:start + size] for start in range(ignore, end, size)]
    parts.sort(key=lambda part: part[key_start:key_start + compare].encode(OEM), reverse=descending)
    return text[:ignore] + "".join(parts) + text[end:]


def word_swap(text, swap_characters=False):
    end = len(text) // 4 * 4
    groups = (text[start:start + 4] for start in range(0, end, 4))
    return "".join(group[::-1] if swap_characters else group[2:] + group[:2]
                   for group in groups) + text[end:]


def word_only(allowed, text):
    selected = set(words(allowed))
    return "".join(pair for pair in words(text) if pair in selected)


def word_replace(search, text, replacement, any_position=False):
    replacements = list(words(replacement))
    pairs = {}
    if not replacements:
        return text
    for index, pattern in enumerate(words(search)):
        pairs.setdefault(pattern, replacements[min(index, len(replacements) - 1)])
    result = []
    start = 0
    while start < len(text):
        pair = text[start:start + 2]
        if pair in pairs:
            result.append(pairs[pair])
            start += 2
        else:
            step = 1 if any_position else 2
            result.append(text[start:start + step])
            start += step
    return "".join(result)


def paired_positions(first, text, second, other):
    if first and second:
        for start in range(min(len(text) - len(first), len(other) - len(second)) + 1):
            if text.startswith(first, start) and other.startswith(second, start):
                yield start


def char_relate(first, text, second, other):
    return next(paired_positions(first, text, second, other), -1) + 1


def char_relative_replace(first, text, second, other, replacement, *unused):
    if not replacement:
        return other
    result = list(other)
    for start in paired_positions(first, text, second, other):
        for offset in range(len(second)):
            result[start + offset] = replacement[min(offset, len(replacement) - 1)]
    return "".join(result)


def word_to_char(search, text, replacements):
    mapping = dict(zip(words(search), replacements))
    if not mapping:
        return text
    result = []
    position = 0
    while position < len(text):
        replacement = mapping.get(text[position:position + 2])
        if replacement is None:
            result.append(text[position])
            position += 1
        else:
            result.append(replacement)
            position += 2
    return "".join(result)


def byte_operation(text, other, *, operation):
    if not other:
        return text
    return bytes(operation(left, right) & 255
                 for left, right in zip(text.encode(OEM), cycle(other.encode(OEM)))).decode(OEM)


def add_ascii(text, value, position=None, _unused=None):
    position = position or len(text)
    if not 1 <= position <= len(text):
        return text
    data = bytearray(text.encode(OEM))
    data[position - 1] = (data[position - 1] + value) & 255
    return data.decode(OEM)


def character_at(text, position=None):
    position = len(text) if position is None else position
    return text[position - 1] if 1 <= position <= len(text) else ""


def asc_pos(text, position=None):
    return char_code(character_at(text, position))


def val_pos(text, position=None):
    character = character_at(text, position)
    return int(character) if character and character in DIGITS[:10] else 0


def pad(text, size, fill=" ", *, side):
    if size <= 0:
        return ""
    char = char_arg(fill)
    if side == "LEFT":
        return text[-size:].rjust(size, char)
    return text[:size].ljust(size, char)


def trim(text, fill=" ", *, side):
    char = char_arg(fill)
    if side == "LEFT":
        return text.lstrip(char)
    if side == "RIGHT":
        return text.rstrip(char)
    return text.strip(char)


def count_padding(text, fill=" ", *, side):
    return len(text) - len(trim(text, fill, side=side))


def justify(text, fill=" ", *, right=False):
    fill = char_arg(fill)
    if right:
        return text.rstrip(fill).rjust(len(text), fill)
    return text.lstrip(fill).ljust(len(text), fill)


def replace_padding(text, replacement=None, fill=" ", *, side):
    if replacement in (None, ""):
        return ""
    fill, replacement = char_arg(fill), char_arg(replacement)
    start = len(text) - len(text.lstrip(fill)) if side != "RIGHT" else 0
    length = len(text) - start
    center = text[start:].rstrip(fill) if side != "LEFT" else text[start:]
    return replacement * start + center + replacement * (length - len(center))


def expand(text, count=1, fill=" "):
    if isinstance(count, str):
        count, fill = 1, count
    if count < 0:
        return ""
    return (char_arg(fill) * (int(count) or 1)).join(text)


def spread(text, size, fill=" "):
    fill = char_arg(fill)
    gaps = list(re.finditer(re.escape(fill) + "+", text))
    if size <= len(text) or not gaps:
        return text
    width, extra = divmod(int(size) - len(text), len(gaps))
    left, right = (extra + 1) // 2, len(gaps) - extra // 2
    parts = []
    previous = 0
    for index, gap in enumerate(gaps):
        parts.append(text[previous:gap.end()])
        parts.append(fill * (width + (index < left or index >= right)))
        previous = gap.end()
    return "".join(parts) + text[previous:]


def pos_char(text, replacement, position=None):
    position = len(text) if position is None else position
    if not 1 <= position <= len(text) or replacement == "":
        return text
    return text[:position - 1] + char_arg(replacement) + text[position:]


def pos_delete(text, position=None, count=0):
    count = count or 0
    position = position or max(1, len(text) + 1 - count)
    if not 1 <= position <= len(text) or count < 1:
        return text
    return text[:position - 1] + text[position - 1 + count:]


def pos_insert(text, inserted, position=None):
    position = len(text) + 1 if position is None else position
    if not 1 <= position <= len(text) + 1:
        return text
    return text[:position - 1] + inserted + text[position - 1:]


def pos_replace(text, replacement, position=None):
    position = max(1, len(text) + 1 - len(replacement)) if position is None else position
    if not 1 <= position <= len(text) + 1:
        return text
    return text[:position - 1] + replacement + text[position - 1 + len(replacement):]


def pos_diff(first, second, ignore=0):
    shortest = min(len(first), len(second))
    ignore = max(0, ignore)
    for index in range(ignore, shortest):
        if first[index] != second[index]:
            return index + 1
    return shortest + 1 if len(first) != len(second) and ignore <= shortest else 0


def pos_equal(first, second, count=None, ignore=0):
    shortest = min(len(first), len(second))
    count = shortest if count is None else count
    if count < 1:
        return 0
    run = 0
    for index in range(max(0, ignore), shortest):
        run = run + 1 if first[index] == second[index] else 0
        if run == count:
            return index - count + 2
    return 0


def pos_matching(text=None, inverse=False, ignore=0, *, matches):
    if not isinstance(text, str):
        return 0
    # The DOS library reads the skip count as an unsigned 16-bit value.
    offset = int(ignore) & 0xFFFF if type(ignore) in NUMERIC_TYPES else 0
    inverted = inverse is True
    return next((position for position, char in enumerate(text[offset:], offset + 1)
                 if matches(char) != inverted), 0)


def range_byte(value):
    if isinstance(value, str):
        return char_code(value[:1])
    if type(value) in NUMERIC_TYPES:
        return int(value) & 0xFF
    return None


def pos_range(low=None, high=None, text=None, inverse=False, ignore=0):
    start, end = range_byte(low), range_byte(high)
    if start is None or end is None:
        return 0
    return pos_matching(text, inverse, ignore, matches=lambda char: start <= char_code(char) <= end)


def tab_options(width, fill):
    width_value = int(width) & 0xFFFF if type(width) in NUMERIC_TYPES else 0
    fill_value = range_byte(fill)
    if fill_value is None and not width_value:
        fill_value = range_byte(width)
    return width_value or 8, bytes((32 if fill_value is None else fill_value,)).decode(OEM)


def tab_expand(text=None, width=None, fill=None):
    if not isinstance(text, str):
        return ""
    width, fill = tab_options(width, fill)
    result = []
    column = 0
    for char in text:
        if char == "\t":
            result.append(fill * (width - column))
            column = 0
        else:
            result.append(char)
            column = 0 if char in TAB_LINE_BREAKS else (column + 1) % width
    return "".join(result)


def tab_pack(text=None, width=None, fill=None):
    if not isinstance(text, str):
        return ""
    width, fill = tab_options(width, fill)
    result = []
    column = pending = 0
    quote = None
    for char in text:
        if char == fill and quote is None and char not in TAB_LINE_BREAKS + "\t":
            column = (column + 1) % width
            pending += 1
            if not column:
                result.append("\t" if pending > 1 else char)
                pending = 0
            continue
        if pending:
            result.append(fill * pending)
            pending = 0
        result.append(char)
        column = 0 if char in TAB_LINE_BREAKS + "\t" else (column + 1) % width
        if char == quote or char in TAB_LINE_BREAKS:
            quote = None
        elif quote is None and char in "'\"":
            quote = char
    result.append(fill * pending)
    return "".join(result)


def like(pattern, text):
    matches = [True] + [False] * len(text)
    for char in pattern:
        updated = [char == "*" and matches[0]]
        for index, value in enumerate(text):
            if char == "*":
                updated.append(updated[index] or matches[index + 1])
            else:
                updated.append(matches[index] and (char == "?" or char == value))
        matches = updated
    return matches[-1]


def string_difference(first, second, replace=3, delete=6, insert=1):
    row = [length * insert for length in range(len(second) + 1)]
    for length, left in enumerate(first, 1):
        updated = [length * delete]
        for index, right in enumerate(second, 1):
            cost = 0 if left == right else replace
            updated.append(min(row[index] + delete, updated[-1] + insert, row[index - 1] + cost))
        row = updated
    return row[-1]


def change_range(low, high, text, replacement=""):
    start, end = char_code(char_arg(low)), char_code(char_arg(high))
    allowed = ((lambda value: start <= value <= end) if start <= end
               else (lambda value: value >= start or value <= end))
    return "".join(replacement if allowed(char_code(char)) else char for char in text)


def range_replace(low, high, text, replacement):
    return change_range(low, high, text, char_arg(replacement))


def token_spans(text, separators, skip=None):
    delimiter = "[" + re.escape(separators or DEFAULT_SEPARATORS) + "]"
    last = 0
    for match in re.finditer(delimiter + "+", text):
        if last < match.start():
            yield last, match.start()
        if skip is not None and skip > 0:
            start = match.start() + (skip if last < match.start() else 0)
            for position in range(start, match.end(), skip):
                yield position, position
        last = match.end()
    if last < len(text):
        yield last, len(text)


def select_occurrence(items, occurrence):
    if not items:
        return None
    if occurrence is None or occurrence == 0:
        return items[-1]
    return items[occurrence - 1] if 1 <= occurrence <= len(items) else None


def at_token(text, separators=None, occurrence=None, skip=None):
    span = select_occurrence(list(token_spans(text, separators, skip)), occurrence)
    return span[0] + 1 if span is not None else 0


def num_token(text, separators=None, skip=None):
    return sum(1 for _ in token_spans(text, separators, skip))


def token_case(text, separators=None, count=None, skip=None, *, upper):
    chars = list(text)
    for number, (start, end) in enumerate(token_spans(text, separators, skip), 1):
        if count and number > count:
            break
        if start < end:
            char = chars[start].upper() if upper else chars[start].lower()
            if len(char) == 1 and char.encode(OEM, errors="ignore"):
                chars[start] = char
    return "".join(chars)


class TokenEnvironment:
    def __init__(self):
        self.text = ""
        self.delimiter = DEFAULT_SEPARATORS[0]
        self.spans = []
        self.cursor = self.start = self.end = 0
        self.context = None
        self.bookmarks = {}
        self.separator_before = self.separator_after = ""

    def select_token(self, text, separators=None, occurrence=None, skip=None):
        if type(separators) in NUMERIC_TYPES and occurrence is None:
            separators, occurrence = None, int(separators)
        span = select_occurrence(list(token_spans(text, separators, skip)), occurrence)
        if span is None:
            self.separator_before = self.separator_after = ""
            return ""
        start, end = span
        self.separator_before = text[start - 1:start] if start else ""
        self.separator_after = text[end:end + 1]
        return text[start:end]

    def separator(self, after=False):
        return self.separator_after if after is True else self.separator_before

    def save(self):
        if self.context is None:
            self.context = token_bytes(8)
            self.bookmarks[self.context] = (self.text, self.delimiter, self.spans)
        fields = (value & 65535 for value in (self.cursor, self.start, self.end))
        return TOKEN_BOOKMARK.pack(self.context, *fields, 1).decode(OEM)

    def restore(self, bookmark=None):
        if isinstance(bookmark, str) and len(bookmark) == TOKEN_BOOKMARK.size:
            context, cursor, start, end, version = TOKEN_BOOKMARK.unpack(bookmark.encode(OEM))
            saved = self.bookmarks.get(context)
            if version == 1 and saved is not None and cursor <= len(saved[2]):
                self.text, self.delimiter, self.spans = saved
                self.context = context
                self.cursor, self.start, self.end = cursor, start, end
        return ""

    def initialize(self, text=None, separators=None, skip=None):
        if isinstance(text, str):
            separators = separators or DEFAULT_SEPARATORS
            self.delimiter = separators[0]
            self.text = text.translate(str.maketrans({char: self.delimiter for char in separators}))
        self.spans = list(token_spans(self.text, self.delimiter, skip))
        self.cursor = self.start = self.end = 0
        self.context = None
        return isinstance(text, str)

    def at(self, last=False):
        return self.end if last else self.start

    def ended(self):
        return self.cursor >= len(self.spans)

    def next(self, text=None):
        if self.ended():
            self.end = max(self.end, len(self.text))
            return ""
        start, end = self.spans[self.cursor]
        self.cursor += 1
        if start != end:
            self.start = start + 1
        self.end = end + 1
        return (self.text if text is None else text)[start:end]


def number_operation(first, second, *remaining, operation):
    result = number_bits(first)
    for other in (second, *remaining):
        result = operation(result, number_bits(other))
    return result


def char_to_bit(text, alphabet=None):
    if not alphabet:
        return -1
    result = 0
    for char in text:
        position = alphabet.find(char)
        if position >= 0:
            result |= 1 << (len(alphabet) - position - 1)
    return result & 0xffff


def bit_to_char(number, alphabet="", aligned=False):
    value = number_bits(number)
    return "".join(char if value & (1 << position) else " " if aligned else ""
                   for position, char in zip(range(len(alphabet) - 1, -1, -1), alphabet))


def checksum(text):
    data = text.encode(OEM)
    total = (sum(data[1:]) << 8) + sum(data)
    return ((len(data) & 255) << 24) | (total & 0xFFFFFF)


def hex_to_str(text=None, *unused):
    return text.encode(OEM).hex().upper() if isinstance(text, str) else ""


def ct53_hex_bytes(text=None, *unused):
    if not isinstance(text, str) or len(text) % 2:
        return ""
    data = text.encode(OEM)

    def nibble(byte):
        return byte - 48 if byte < 65 else (byte & 0xdf) - 55

    return bytes(((nibble(high) << 4) | nibble(low)) & 255
                 for high, low in zip(data[::2], data[1::2])).decode(OEM)


def str_to_hex(text, *unused):
    data = text.encode(OEM)
    if len(data) % 2:
        return ""

    def nibble(byte):
        return byte - ord("0") if byte <= ord("9") else (byte & 0xdf) - ord("A") + 10

    return bytes((nibble(first) * 16 + nibble(second)) & 255
                 for first, second in zip(data[::2], data[1::2])).decode(OEM)


def number_to_string(number, base=10, width=0, fill=" "):
    if not 2 <= base <= len(DIGITS):
        return ""
    value = int(number) & 0xffffffff
    digits = []
    while value or not digits:
        value, digit = divmod(value, base)
        digits.append(DIGITS[digit])
    text = "".join(reversed(digits))
    return text.rjust(width, char_arg(fill))


def string_to_number(text, base=10):
    if not 2 <= base <= len(DIGITS):
        return 0
    result = 0
    for char in text.lstrip(" ").upper():
        digit = DIGITS.find(char)
        if not 0 <= digit < base:
            break
        result = result * base + digit
    return result


def float_to_string(value=None):
    value = value if type(value) in NUMERIC_TYPES else 0
    return FLOAT64_LE.pack(value).decode(OEM)


def string_to_float(text=None):
    if not isinstance(text, str) or len(text) < FLOAT64_LE.size:
        return 0
    value, = FLOAT64_LE.unpack(text[:FLOAT64_LE.size].encode(OEM))
    return Decimal(str(value)) if isfinite(value) else 0


def value_to_string(value=None):
    if isinstance(value, str):
        return value
    if type(value) in NUMERIC_TYPES:
        return float_to_string(value)
    if isinstance(value, ClipperDate):
        return value.dbf_text()
    if isinstance(value, bool):
        return "T" if value else "F"
    return ""


def file_string(name, length=None, offset=None, stop_at_ctrl_z=False):
    length = 65520 if length is None else min(65520, max(0, length))
    try:
        with data_path(name, "").open("rb") as stream:
            stream.seek(max(0, offset or 0))
            raw = stream.read(length)
    except OSError:
        return ""
    if stop_at_ctrl_z:
        raw = raw.partition(b"\x1a")[0]
    return raw.decode(OEM)


class Search:
    def __init__(self):
        self.overlap = False
        self.wild_mode = 0
        self.wildcard = "?"

    def set_overlap(self, value=None):
        previous = self.overlap
        if type(value) is bool:
            self.overlap = value
        return previous

    def set_wildcard(self, mode=None, wildcard=None):
        previous = self.wild_mode
        if type(mode) is int and mode in (0, 1):
            self.wild_mode = mode
        if isinstance(wildcard, str) and wildcard:
            self.wildcard = wildcard[0]
        return previous

    def positions(self, search, text, ignore):
        if not search or (self.wild_mode and search.startswith(self.wildcard)):
            return
        position = max(0, ignore)
        pattern = None
        if self.wild_mode and self.wildcard in search:
            pattern = re.compile("".join("." if char == self.wildcard else re.escape(char)
                                         for char in search), re.DOTALL)
        while True:
            if pattern is None:
                position = text.find(search, position)
                if position < 0:
                    return
            else:
                match = pattern.search(text, position)
                if match is None:
                    return
                position = match.start()
            yield position + 1
            position += 1 if self.overlap else len(search)

    def num_at(self, search, text, ignore=0):
        return sum(1 for _ in self.positions(search, text, ignore))

    def at_num(self, search, text, occurrence=None, ignore=0):
        return select_occurrence(list(self.positions(search, text, ignore)), occurrence) or 0

    def before(self, search, text, occurrence=None, ignore=0):
        position = self.at_num(search, text, occurrence, ignore)
        return text[:position - 1] if position else ""

    def after(self, search, text, occurrence=None, ignore=0):
        position = self.at_num(search, text, occurrence, ignore)
        return text[position - 1 + len(search):] if position else ""

    def adjust(self, search, text, target, occurrence=None, ignore=0, fill=" "):
        position = self.at_num(search, text, occurrence, ignore)
        if not position or target < 1:
            return text
        fill = char_arg(fill)
        distance = target - position
        offset = position - 1
        if distance >= 0:
            return text[:offset] + fill * distance + text[offset:]
        start = offset + distance
        if text[start:offset] == fill * -distance:
            return text[:start] + text[offset:]
        return text

    def at_replace(self, search, text, replacement, occurrence=None, only=False):
        if not search or search == replacement:
            return text
        if only:
            offset = 0
            positions = []
            while (position := text.find(search, offset)) >= 0:
                positions.append(position)
                offset = position + (1 if self.overlap else len(search))
            position = select_occurrence(positions, occurrence)
            return (text[:position] + replacement + text[position + len(search):]
                    if position is not None else text)
        cursor, replaced = 0, 0
        while (not occurrence or replaced < occurrence) and (position := text.find(search, cursor)) >= 0:
            text = text[:position] + replacement + text[position + len(search):]
            replaced += 1
            if self.overlap and len(replacement) <= len(search):
                cursor = position + (len(replacement) == len(search))
            else:
                cursor = position + len(replacement)
        return text


def blank_value(value=None, preserve=False):
    if isinstance(value, str):
        return " " * len(value) if preserve is True else ""
    if type(value) in NUMERIC_TYPES:
        return 0
    if isinstance(value, ClipperDate):
        return EMPTY_DATE
    if isinstance(value, list):
        return []
    return False


def complement(value=None):
    if isinstance(value, str):
        return bytes(byte ^ 255 for byte in value.encode("cp437")).decode("cp437")
    if type(value) is bool:
        return not value
    if type(value) in NUMERIC_TYPES:
        return -value
    if isinstance(value, ClipperDate):
        return ClipperDate(4537847 - value.julian) if value.julian else ClipperDate.from_parts(3000, 1, 1)
    return None


TOOLS_FUNCTIONS = {
    "FONTROTATE": font_rotate,
    "BLANK": blank_value, "COMPLEMENT": complement, "NUL": lambda *args: "",
    "TOOLVER": lambda check=False: "0.00" if check is True else "5.30 - 3.0b",
    **CONVERSIONS,
    **DATE_TOOLS,
    **NUMBER_TOOLS,
    "ADDASCII": add_ascii, "ASCPOS": asc_pos, "VALPOS": val_pos,
    "PADLEFT": partial(pad, side="LEFT"),
    "PADRIGHT": partial(pad, side="RIGHT"),
    "JUSTLEFT": justify, "JUSTRIGHT": partial(justify, right=True),
    "REPLLEFT": partial(replace_padding, side="LEFT"),
    "REPLRIGHT": partial(replace_padding, side="RIGHT"),
    "REPLALL": partial(replace_padding, side="BOTH"),
    "EXPAND": expand, "CHARSPREAD": spread,
    "CHAREVEN": lambda text: text[1::2], "CHARODD": lambda text: text[::2],
    "CHARLIST": char_list, "CHARNOLIST": char_no_list, "CHARMIRR": char_mirror, "CHARMIX": char_mix,
    "CHARONE": partial(unique_neighbors, size=1), "CHARONLY": char_only, "CHARREM": char_remove,
    "CHARREPL": char_replace, "CHARSORT": char_sort, "CHARSWAP": char_swap,
    "WORDONE": partial(unique_neighbors, size=2), "WORDONLY": word_only, "WORDSWAP": word_swap,
    "WORDTOCHAR": word_to_char, "WORDREPL": word_replace,
    "CHARRELA": char_relate, "CHARRELREP": char_relative_replace,
    "CHARADD": partial(byte_operation, operation=operator.add),
    "CHARAND": partial(byte_operation, operation=operator.and_),
    "CHAROR": partial(byte_operation, operation=operator.or_),
    "CHARXOR": partial(byte_operation, operation=operator.xor),
    "CHARNOT": lambda text: bytes(char ^ 255 for char in text.encode(OEM)).decode(OEM),
    "COUNTLEFT": partial(count_padding, side="LEFT"), "COUNTRIGHT": partial(count_padding, side="RIGHT"),
    "REMALL": partial(trim, side="BOTH"), "REMLEFT": partial(trim, side="LEFT"),
    "REMRIGHT": partial(trim, side="RIGHT"),
    "POSCHAR": pos_char, "POSDEL": pos_delete, "POSDIFF": pos_diff, "POSEQUAL": pos_equal,
    "POSINS": pos_insert, "POSREPL": pos_replace,
    "POSALPHA": partial(pos_matching, matches=ascii_letters.__contains__),
    "POSLOWER": partial(pos_matching, matches=ascii_lowercase.__contains__),
    "POSUPPER": partial(pos_matching, matches=ascii_uppercase.__contains__),
    "POSRANGE": pos_range,
    "TABEXPAND": tab_expand, "TABPACK": tab_pack,
    "CHARPACK": char_pack, "CHARUNPACK": char_unpack,
    "RANGEREM": change_range, "RANGEREPL": range_replace,
    "ATTOKEN": at_token, "NUMTOKEN": num_token,
    "TOKENLOWER": partial(token_case, upper=False), "TOKENUPPER": partial(token_case, upper=True),
    "LIKE": like, "STRDIFF": string_difference,
    "NUMAND": partial(number_operation, operation=operator.and_),
    "NUMOR": partial(number_operation, operation=operator.or_),
    "NUMXOR": partial(number_operation, operation=operator.xor),
    "NUMNOT": lambda value: number_bits(value) ^ 65535,
    "NTOC": number_to_string, "CTON": string_to_number,
    "FTOC": float_to_string, "CTOF": string_to_float, "XTOC": value_to_string,
    "CTOBIT": char_to_bit, "BITTOC": bit_to_char, "CHECKSUM": checksum,
    "HEXTOSTR": hex_to_str, "STRTOHEX": str_to_hex,
    "COLORTON": color_to_number, "NTOCOLOR": number_to_color,
    "LTOC": lambda value=None: "T" if value is True else "F",
    "LTON": lambda value=None: int(value is True),
    "FILESTR": file_string,
}

TOOLS_REFERENCE_ARGUMENTS = {
    "CRYPT": 0,
    "FONTROTATE": 0,
    "POSCHAR": 0, "CHARSORT": 0, "JUSTLEFT": 0, "JUSTRIGHT": 0,
    "REPLLEFT": 0, "REPLRIGHT": 0, "REPLALL": 0, "WORDREPL": 1, "CHARRELREP": 3,
}

SEARCH_FUNCTIONS = {
    "AFTERATNUM": Search.after, "ATADJUST": Search.adjust, "ATNUM": Search.at_num,
    "ATREPL": Search.at_replace, "BEFORATNUM": Search.before, "CSETATMUPA": Search.set_overlap,
    "NUMAT": Search.num_at, "SETATLIKE": Search.set_wildcard,
}
