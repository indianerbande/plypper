"""Clipper DBFMDX tags and their disk representation."""

from bisect import bisect_left
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from itertools import groupby, pairwise
import struct

from .dates import ClipperDate
from .dbf import FIELD_NAME
from .ndx import batches
from .ntx import Index, KeyExpression, KeyLayout, REVERSE_BYTES
from .numeric import NUMERIC_TYPES


SECTOR = 512
DEFAULT_PAGE = 1024
DIRECTORY_ROOT = 529
DIRECTORY = 544
SLOT_SIZE = 32
MAX_TAGS = 47
TAG_TEXT = 24
PREDICATE_FLAG = 245
FIRST_NODE = 248
PREDICATE_TEXT = 762
WORD = struct.Struct("<I")
NODE = struct.Struct("<II")
DOUBLE = struct.Struct("<d")
NUMERIC_WIDTH = 12
EXPONENT_BIAS = 52
DIGITS = 20
DESCENDING = 8
UNIQUE = 64


def numeric_key(value, decimals=None):
    """Produce a sortable BCD key followed by its on-disk digit count."""
    number = Decimal(str(value))
    if not number.is_finite():
        raise ValueError("An MDX numeric key must be finite")
    if not number:
        return b"\x01" + bytes(NUMERIC_WIDTH)
    sign, digits, exponent = number.as_tuple()
    power = EXPONENT_BIAS + len(digits) + exponent
    if not 0 <= power <= 255:
        raise ValueError("MDX numeric key exponent is out of range")
    padding = max(0, decimals + exponent) if decimals is not None else 0
    count = min(len(digits) + padding, DIGITS)
    digits = digits[:DIGITS] + (0,) * max(0, DIGITS - len(digits))
    magnitude = bytes([power, *(high << 4 | low for high, low in zip(digits[::2], digits[1::2]))])
    return bytes([0 if sign else 2]) + (magnitude.translate(REVERSE_BYTES) if sign else magnitude) + bytes([count])


def unpack_number(raw):
    power, flags, *digits = raw
    count, negative = (flags & 0x7c) >> 2, bool(flags & 0x80)
    if count > DIGITS or any(digit >> 4 > 9 or digit & 15 > 9 for digit in digits):
        raise ValueError("Invalid MDX BCD key")
    if not count:
        if any(digits):
            raise ValueError("Invalid MDX zero key")
        return numeric_key(0)
    magnitude = bytes([power, *digits])
    if negative:
        magnitude = magnitude.translate(REVERSE_BYTES)
    return bytes([0 if negative else 2]) + magnitude + bytes([count])


def pack_number(key):
    sign, *magnitude, count = key
    if sign == 1:
        return bytes([EXPONENT_BIAS, 1]) + bytes(10)
    negative = sign == 0
    data = bytes(magnitude)
    if negative:
        data = data.translate(REVERSE_BYTES)
    return bytes([data[0], count << 2 | 1 | (128 if negative else 0)]) + data[1:]


@dataclass(frozen=True)
class MdxKey(KeyExpression):
    @classmethod
    def bind(cls, text, table, compile_expression, header=None):
        text = text.strip()
        if not text or len(text.encode("cp437")) >= PREDICATE_FLAG - TAG_TEXT:
            raise ValueError("Invalid MDX key expression length")
        field = next((field for field in table.fields if field.name == text.upper()), None)
        evaluate = None
        if field is not None:
            kind = field.kind
            width = field.length if kind == "C" else NUMERIC_WIDTH if kind == "N" else 8
        else:
            if compile_expression is None:
                raise ValueError(f"This MDX index requires a Clipper expression evaluator: {text}")
            evaluate = compile_expression(text)
            sample = table.records[0] if table.records else b" " * table.record_size
            value = evaluate(table, sample, 1)
            if isinstance(value, str):
                kind, width = "C", header[1] if header else len(value.encode("cp437"))
            elif isinstance(value, ClipperDate):
                kind, width = "D", 8
            elif type(value) in NUMERIC_TYPES:
                kind, width = "N", NUMERIC_WIDTH
            else:
                raise ValueError("An MDX expression must return a character, numeric or date key")
        if kind not in ("C", "N", "D") or not 1 <= width <= 256:
            raise ValueError("Unsupported MDX key layout")
        if header is not None and header != (kind, width):
            raise ValueError("MDX key layout differs from its expression")
        return cls(text, KeyLayout(kind, width), field, evaluate)

    def encode(self, value):
        kind = self.layout.kind
        if kind == "C" and isinstance(value, str):
            return value.encode("cp437")[:self.layout.length]
        if kind == "N" and type(value) in NUMERIC_TYPES:
            return numeric_key(value, decimals=None if type(value) is int else 2)
        if kind == "D" and isinstance(value, ClipperDate):
            return value.julian.to_bytes(8, "big")
        raise ValueError(f"Invalid MDX {kind} key: {value!r}")

    def for_record(self, table, record, recno):
        if self.field is None:
            value = self.evaluate(table, record, recno)
        else:
            raw = record[self.field.span]
            if self.layout.kind == "C":
                return bytes(raw)
            value = self.field.decode(raw)
            if self.layout.kind == "N":
                return numeric_key(value, self.field.decimals)
        return self.encode(value).ljust(self.layout.length)

    def token(self, value):
        return value[:-1] if self.layout.kind == "N" else value

    def decode(self, key):
        if self.layout.kind == "C":
            return key.decode("cp437")
        if self.layout.kind == "D":
            return ClipperDate(int.from_bytes(key, "big"))
        power, flags, *bcd = pack_number(key)
        count = (flags & 0x7c) >> 2
        digits = tuple(digit for pair in bcd for digit in (pair >> 4, pair & 15))[:count]
        if not digits:
            return Decimal(0)
        return Decimal((int(bool(flags & 0x80)), digits, power - EXPONENT_BIAS - count))

    def from_disk(self, raw):
        if self.layout.kind == "N":
            return unpack_number(raw)
        if self.layout.kind == "D":
            value, = DOUBLE.unpack(raw)
            return int(value).to_bytes(8, "big")
        return raw

    def to_disk(self, value):
        if self.layout.kind == "N":
            return pack_number(value)
        if self.layout.kind == "D":
            return DOUBLE.pack(int.from_bytes(value, "big"))
        return value


@dataclass
class MdxTag(Index):
    name: str = ""
    condition: str = ""
    predicate: object = None

    def depends_on(self, field):
        return self.predicate is not None or super().depends_on(field)

    def record_key(self, table, record, recno):
        if self.predicate is not None:
            included = self.predicate(table, record, recno)
            if type(included) is not bool:
                raise ValueError("MDX FOR expression must return a logical value")
            if not included:
                return None
        return super().record_key(table, record, recno)

    def sort_key(self, entry):
        key, recno = entry
        token = self.key.token(key)
        return (token.translate(REVERSE_BYTES) if self.descending else token), recno

    def rebuild(self, table, progress=None):
        entries = []
        for recno, record in enumerate(table.records, 1):
            value = self.record_key(table, record, recno)
            if value is not None:
                entries.append((value, recno))
            if progress is not None and not progress(table, record, recno):
                break
        entries.sort(key=self.sort_key)
        if self.unique:
            entries = [next(group) for _, group in groupby(entries, lambda entry: self.key.token(entry[0]))]
        return replace(self, entries=entries)

    def lower_bound(self, key, recno=0):
        return bisect_left(self.entries, self.sort_key((key, recno)), key=self.sort_key)

    def insertion_position(self, key, recno):
        return self.lower_bound(key, 0 if self.unique else recno)

    def find_entry(self, key, recno):
        if key is not None:
            position = self.lower_bound(key, recno)
            if position < len(self.entries) and self.sort_key(self.entries[position]) == self.sort_key((key, recno)):
                return position
        # A detached MDX can contain an older key for this physical record.
        return next((i for i, (_, number) in enumerate(self.entries) if number == recno), None)

    def same_key(self, left, right):
        return self.key.token(left) == self.key.token(right)

    def seek_match(self, candidate, query):
        if self.key.layout.kind == "N" and not self.descending:
            return self.same_key(candidate, query)
        return super().seek_match(candidate, query)


def item_size(width):
    return WORD.size + (width + 3) // 4 * 4


def capacity(page_size, width):
    return (page_size - NODE.size - WORD.size) // item_size(width)


def read_mdx(path, table, compile_expression=None):
    data = path.read_bytes()
    if len(data) < 4 * SECTOR or len(data) % SECTOR or data[0] != 2:
        raise ValueError(f"Invalid MDX header: {path}")
    sectors, page_size = struct.unpack_from("<HH", data, 20)
    count, = struct.unpack_from("<H", data, 28)
    if (page_size < DEFAULT_PAGE or sectors * SECTOR != page_size or count > MAX_TAGS
            or data[26] != SLOT_SIZE):
        raise ValueError(f"Unsupported MDX header layout: {path}")

    used = set()

    def page(number):
        address = number * SECTOR
        if address < 4 * SECTOR or address + page_size > len(data) or number in used:
            raise ValueError(f"Invalid or repeated MDX page {number}: {path}")
        used.add(number)
        return data[address:address + page_size]

    tags = []
    for i in range(count):
        slot = DIRECTORY + i * SLOT_SIZE
        number, = WORD.unpack_from(data, slot)
        name = data[slot + 4:slot + 15].split(b"\0", 1)[0].decode("ascii").rstrip()
        if not FIELD_NAME.fullmatch(name) or any(tag.name == name for tag in tags):
            raise ValueError(f"Invalid MDX tag name in {path}")
        header = page(number)
        root, = WORD.unpack_from(header)
        flags, kind = header[8], chr(header[9])
        width, limit, _, stride = struct.unpack_from("<HHHH", header, 12)
        if (stride != item_size(width) or not 1 <= limit <= capacity(page_size, width)
                or flags & ~(0x10 | DESCENDING | UNIQUE)):
            raise ValueError(f"Unsupported MDX tag layout: {name}")
        expression = header[TAG_TEXT:PREDICATE_FLAG].split(b"\0", 1)[0].decode("cp437")
        condition = (header[PREDICATE_TEXT:].split(b"\0", 1)[0].decode("cp437")
                     if header[PREDICATE_FLAG] else "")
        if header[PREDICATE_FLAG] and (not condition or compile_expression is None):
            raise ValueError(f"Cannot bind the MDX FOR expression: {name}")
        key = MdxKey.bind(expression, table, compile_expression, (kind, width))
        predicate = compile_expression(condition) if condition else None
        tag = MdxTag(path, key, [], bool(flags & UNIQUE), bool(flags & DESCENDING), name, condition, predicate)
        fill_entries(tag, root, page, len(table.records), width, stride, limit)
        tags.append(tag)
    return tags


def fill_entries(tag, root, page, record_count, width, stride, limit):
    pending, records = [root], set()
    while pending:
        block = page(pending.pop())
        count, _ = NODE.unpack_from(block)
        if count > limit:
            raise ValueError(f"MDX page exceeds its capacity: {tag.name}")
        next_page, = WORD.unpack_from(block, NODE.size + count * stride)
        if next_page:
            children = [WORD.unpack_from(block, NODE.size + i * stride)[0] for i in range(count)]
            pending.extend(reversed([*children, next_page]))
            continue
        for i in range(count):
            offset = NODE.size + i * stride
            recno, = WORD.unpack_from(block, offset)
            if not 1 <= recno <= record_count or recno in records:
                raise ValueError(f"Invalid MDX record number: {tag.name}")
            offset += WORD.size
            key = tag.key.from_disk(block[offset:offset + width])
            records.add(recno)
            tag.entries.append((key, recno))
    if any(tag.sort_key(left) > tag.sort_key(right) or (tag.unique and tag.same_key(left[0], right[0]))
           for left, right in pairwise(tag.entries)):
        raise ValueError(f"MDX entries are out of order: {tag.name}")


def directory_links(tags):
    links = [[0, 0, 0] for _ in tags]
    for index, tag in enumerate(tags[1:], 1):
        parent = 0
        while True:
            side = int(tag.name > tags[parent].name)
            position = links[parent][side]
            if not position:
                links[parent][side] = index + 1
                links[index][2] = parent + 1
                break
            parent = position - 1
    return links


def write_tag(data, tag):
    header = len(data) // SECTOR
    data.extend(bytes(DEFAULT_PAGE))
    first = len(data) // SECTOR
    width = tag.key.layout.length
    stride, limit = item_size(width), capacity(DEFAULT_PAGE, width)
    previous = 0

    def append(items, rightmost=0):
        nonlocal previous
        address = len(data) // SECTOR
        page = bytearray(DEFAULT_PAGE)
        NODE.pack_into(page, 0, len(items), previous)
        for i, (value, pointer) in enumerate(items):
            offset = NODE.size + i * stride
            WORD.pack_into(page, offset, pointer)
            offset += WORD.size
            page[offset:offset + width] = tag.key.to_disk(value)
        WORD.pack_into(page, NODE.size + len(items) * stride, rightmost)
        data.extend(page)
        previous = address
        return address

    nodes = []
    for entries in batches(tag.entries, limit):
        nodes.append((append(entries), entries[-1][0] if entries else None))
    while len(nodes) > 1:
        parents = []
        for children in batches(nodes, limit + 1):
            right, highest = children[-1]
            parents.append((append([(value, pointer) for pointer, value in children[:-1]], right), highest))
        nodes = parents

    offset = header * SECTOR
    flags = 0x10 | (DESCENDING if tag.descending else 0) | (UNIQUE if tag.unique else 0)
    struct.pack_into("<IIBB2xHHHH3xB", data, offset, nodes[0][0], len(data) // SECTOR - first,
                     flags, ord(tag.key.layout.kind), width, limit, 0, stride, int(tag.unique))
    text = tag.key.text.encode("cp437")
    data[offset + TAG_TEXT:offset + TAG_TEXT + len(text)] = text
    struct.pack_into("<II", data, offset + FIRST_NODE, first, previous)
    if tag.condition:
        condition = tag.condition.encode("cp437")
        if len(condition) >= DEFAULT_PAGE - PREDICATE_TEXT:
            raise ValueError("MDX FOR expression is too long")
        data[offset + PREDICATE_FLAG] = 1
        data[offset + PREDICATE_TEXT:offset + PREDICATE_TEXT + len(condition)] = condition
    return header, flags


def encode_mdx(table, tags, *, production=False):
    if len(tags) > MAX_TAGS:
        raise ValueError("An MDX file can contain at most 47 tags")
    data = bytearray(4 * SECTOR)
    data[0] = 2
    data[DIRECTORY_ROOT] = int(bool(tags))
    table_name = table.path.stem.upper().encode("cp437")[:16]
    data[4:4 + len(table_name)] = table_name
    struct.pack_into("<HHBBBxH", data, 20, DEFAULT_PAGE // SECTOR, DEFAULT_PAGE,
                     int(production), 48, SLOT_SIZE, len(tags))
    today = date.today()
    data[44:47] = bytes((today.year % 100, today.month, today.day))
    for i, (links, tag) in enumerate(zip(directory_links(tags), tags)):
        header, flags = write_tag(data, tag)
        pos = DIRECTORY + i * SLOT_SIZE
        WORD.pack_into(data, pos, header)
        name = tag.name.encode("ascii")
        data[pos + 4:pos + 4 + len(name)] = name
        data[pos + 15:pos + 19] = bytes([flags, *links])
        data[pos + 20] = ord(tag.key.layout.kind)
    WORD.pack_into(data, 32, len(data) // SECTOR)
    return bytes(data)
