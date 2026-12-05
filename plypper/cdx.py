"""Read and write structural CDX indexes with 512-byte pages."""

from bisect import bisect_left
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import groupby, pairwise
from operator import itemgetter
import math
import struct

from .dbf import FIELD_NAME
from .dates import ClipperDate
from .ntx import Index, KeyExpression, KeyLayout, REVERSE_BYTES
from .numeric import NUMERIC_TYPES


PAGE = 512
HEADER = 1024
NO_PAGE = 0xffffffff
ROOT = 1
LEAF = 2
NODE = struct.Struct("<HHII")
LEAF_LAYOUT = struct.Struct("<HIBBBBBB")


@dataclass(frozen=True)
class CdxKey(KeyExpression):
    @classmethod
    def bind(cls, expression, table, compile_expression=None, width=None):
        expression = expression.strip()
        field = next((item for item in table.fields if item.name == expression.strip().upper()), None)
        evaluate = None
        if field is not None:
            kind = field.kind
            length = field.length if kind == "C" else 1 if kind == "L" else 8
        elif compile_expression is not None:
            evaluate = compile_expression(expression)
            sample = table.records[0] if table.records else b" " * table.record_size
            value = evaluate(table, sample, 1)
            if isinstance(value, str):
                kind, length = "C", width if width is not None else len(value.encode("cp437"))
            elif isinstance(value, ClipperDate):
                kind, length = "D", 8
            elif type(value) is bool:
                kind, length = "L", 1
            elif type(value) in NUMERIC_TYPES:
                kind, length = "N", 8
            else:
                raise ValueError(f"Unsupported CDX key value: {value!r}")
        else:
            raise ValueError(f"Unsupported CDX key expression: {expression}")
        if (kind not in ("C", "N", "D", "L") or not 1 <= length <= 240
                or (width is not None and width != length)):
            raise ValueError("Unsupported CDX key layout")
        return cls(expression, KeyLayout(kind, length), field=field, evaluate=evaluate)

    def encode(self, value):
        kind = self.layout.kind
        if kind == "C" and isinstance(value, str):
            return value.encode("cp437")[:self.layout.length]
        if kind == "L" and type(value) is bool:
            return b"T" if value else b"F"
        if kind == "D" and isinstance(value, ClipperDate):
            return ordered_double(value.julian)
        if kind == "N" and type(value) in NUMERIC_TYPES:
            return ordered_double(value)
        raise ValueError(f"Invalid CDX {kind} key: {value!r}")

    def decode(self, raw):
        if self.layout.kind == "C":
            return raw.decode("cp437")
        if self.layout.kind == "L":
            return raw == b"T"
        sign = 1 << 63
        bits = int.from_bytes(raw, "big")
        bits ^= sign if bits & sign else 0xffffffffffffffff
        value, = struct.unpack(">d", bits.to_bytes(8, "big"))
        return ClipperDate(int(value)) if self.layout.kind == "D" else Decimal(str(value))

    def for_record(self, table, record, recno):
        if self.field is None:
            value = self.evaluate(table, record, recno)
        else:
            raw = record[self.field.span]
            if self.layout.kind == "C":
                return bytes(raw)
            value = self.field.decode(raw)
        return self.encode(value).ljust(self.layout.length)


def ordered_double(value):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("CDX keys require a finite number")
    bits, = struct.unpack(">Q", struct.pack(">d", value or 0.0))
    sign = 1 << 63
    bits ^= 0xffffffffffffffff if bits & sign else sign
    return struct.pack(">Q", bits)


@dataclass
class CdxTag(Index):
    name: str = ""
    condition: str = ""
    predicate: object = None
    custom: bool = False

    def depends_on(self, field):
        return not self.custom and (self.predicate is not None or super().depends_on(field))

    def record_key(self, table, record, recno):
        return None if self.custom else self.indexed_key(table, record, recno)

    def indexed_key(self, table, record, recno):
        if self.predicate is not None:
            included = self.predicate(table, record, recno)
            if type(included) is not bool:
                raise ValueError("CDX FOR expression must return a logical value")
            if not included:
                return None
        return self.key.for_record(table, record, recno)

    def rebuild(self, table, progress=None, *, record_numbers=None):
        entries = []
        if record_numbers is None:
            record_numbers = range(1, len(table.records) + 1)
        for number in record_numbers:
            record = table.records[number - 1]
            if (key := self.indexed_key(table, record, number)) is None:
                continue
            if progress is not None and not progress(table, record, number, len(entries)):
                break
            entries.append((key, number))
        else:
            if progress is not None:
                progress(table, b" " * table.record_size, len(table.records) + 1, len(entries))
        entries.sort()
        if self.unique:
            entries = [next(group) for _, group in groupby(entries, key=itemgetter(0))]
        if self.descending:
            entries.reverse()
        return replace(self, entries=entries)

    def lower_bound(self, key, recno=0):
        if not self.descending:
            return super().lower_bound(key, recno)
        return bisect_left(self.entries, (key.translate(REVERSE_BYTES), -(recno or NO_PAGE)),
                           key=descending_cdx_key)

    def insertion_position(self, key, recno):
        return self.lower_bound(key, 0 if self.unique else recno)


def expression_header(data, offset):
    if offset % PAGE or not 0 <= offset <= len(data) - HEADER:
        raise ValueError("Invalid CDX tag header address")
    block = data[offset:offset + HEADER]
    root, = struct.unpack_from("<I", block)
    width, opts, signature = struct.unpack_from("<HBB", block, 12)
    if not 1 <= width <= 240 or signature != 1 or block[499]:
        raise ValueError("Unsupported CDX tag format")
    descending, filter_offset, filter_size, expr_offset, expr_size = struct.unpack_from("<5H", block, 502)
    if expr_offset + expr_size > PAGE or filter_offset + filter_size > PAGE:
        raise ValueError("Invalid CDX tag expression offset")
    condition = block[PAGE + filter_offset:PAGE + filter_offset + filter_size].split(b"\0", 1)[0].decode("cp437")
    if opts & ~0xed or bool(opts & 8) != bool(condition) or descending not in (0, 1):
        raise ValueError("Unsupported CDX tag options")
    expression = block[PAGE + expr_offset:PAGE + expr_offset + expr_size].split(b"\0", 1)[0].decode("cp437")
    return root, width, opts, bool(descending), expression, condition


def read_tree(data, root, width, padding, *, allow_duplicates=False):
    pending = [root]
    seen = set()
    entries = []
    while pending:
        address = pending.pop()
        if address < HEADER or address + PAGE > len(data) or address % PAGE or address in seen:
            raise ValueError("Invalid or repeated CDX page address")
        seen.add(address)
        page = data[address:address + PAGE]
        flags, count, _, _ = NODE.unpack_from(page)
        if flags & ~(ROOT | LEAF) or bool(flags & ROOT) != (address == root):
            raise ValueError("Invalid CDX page type")
        if flags & LEAF:
            entries.extend(read_leaf(page, count, width, padding))
        else:
            size = width + 8
            if count == 0 or NODE.size + count * size > PAGE:
                raise ValueError("Invalid CDX branch size")
            children = [struct.unpack_from(">I", page, NODE.size + item * size + width + 4)[0]
                        for item in range(count)]
            pending.extend(reversed(children))
    if any(left > right or (left == right and not allow_duplicates) for left, right in pairwise(entries)):
        raise ValueError("Invalid CDX key order or unsupported collation")
    return entries


def read_leaf(page, count, width, padding):
    free, rec_mask, _, _, rec_bits, dup_bits, trail_bits, size = LEAF_LAYOUT.unpack_from(page, NODE.size)
    start = NODE.size + LEAF_LAYOUT.size
    front = start + count * size
    if (not 1 <= size <= 8 or not 1 <= rec_bits <= 32 or dup_bits > 8 or trail_bits > 8
            or rec_bits + dup_bits + trail_bits != size * 8 or front > PAGE):
        raise ValueError("Invalid CDX leaf format")
    end = PAGE
    previous = b""
    for offset in range(start, front, size):
        packed = int.from_bytes(page[offset:offset + size], "little")
        duplicate = (packed >> rec_bits) & ((1 << dup_bits) - 1)
        trailing = packed >> (rec_bits + dup_bits)
        length = width - duplicate - trailing
        if duplicate > len(previous) or length < 0 or end - length < front:
            raise ValueError("Invalid compressed CDX key")
        previous = previous[:duplicate] + page[end - length:end] + padding * trailing
        end -= length
        yield previous, packed & rec_mask
    if end - front != free:
        raise ValueError("Invalid CDX free space count")


def read_cdx(path, table, compile_expression=None):
    data = path.read_bytes()
    if len(data) < HEADER + PAGE or len(data) % PAGE:
        raise ValueError(f"Invalid CDX file length: {path}")
    root, width, opts, _, _, condition = expression_header(data, 0)
    if not opts & 0x80 or width != 10 or condition:
        raise ValueError("Expected a structural CDX directory")
    directory = read_tree(data, root, width, b" ")
    tags = []
    for raw_name, offset in sorted(directory, key=lambda item: item[1]):
        name = raw_name.rstrip(b" \0").decode("ascii")
        tag_root, tag_width, options, descending, expression, condition = expression_header(data, offset)
        key = CdxKey.bind(expression, table, compile_expression, tag_width)
        if not FIELD_NAME.fullmatch(name) or tag_width != key.layout.length or options & 0x80:
            raise ValueError(f"Unsupported CDX tag: {name}")
        entries = read_tree(data, tag_root, tag_width, b" " if key.layout.kind == "C" else b"\0",
                            allow_duplicates=bool(options & 4))
        if any(not 1 <= recno <= len(table.records) for _, recno in entries):
            raise ValueError(f"Invalid CDX record reference: {name}")
        if descending:
            entries.reverse()
        if condition and compile_expression is None:
            raise ValueError("A conditional CDX tag requires a Clipper expression evaluator")
        predicate = compile_expression(condition) if condition else None
        tags.append(CdxTag(path, key, entries, bool(options & 1), descending, name, condition, predicate,
                           custom=bool(options & 4)))
    return tags


def descending_cdx_key(entry):
    return entry[0].translate(REVERSE_BYTES), -entry[1]


def tag_header(root, width, flags, expression="", descending=False, condition=""):
    data = bytearray(HEADER)
    struct.pack_into("<I", data, 0, root)
    struct.pack_into("<HBB", data, 12, width, flags, 1)
    encoded = expression.encode("cp437") + b"\0"
    filter_bytes = condition.encode("cp437") + b"\0"
    if len(encoded) + len(filter_bytes) > PAGE:
        raise ValueError("CDX expressions exceed the tag header")
    struct.pack_into("<5H", data, 502, descending, len(encoded), len(filter_bytes), 0, len(encoded))
    data[PAGE:PAGE + len(encoded) + len(filter_bytes)] = encoded + filter_bytes
    return data


def split_leaves(entries, width, size, padding):
    stored = []
    previous = b""
    used = 0
    limit = PAGE - NODE.size - LEAF_LAYOUT.size
    for key, recno in entries:
        trimmed = key.rstrip(padding)
        common = next((index for index, (left, right) in enumerate(zip(previous, trimmed))
                       if left != right), min(len(previous), len(trimmed)))
        suffix = trimmed[common:]
        if used + size + len(suffix) > limit:
            yield stored
            common, suffix, stored, used = 0, trimmed, [], 0
        stored.append((key, recno, suffix, common, width - len(trimmed)))
        previous = trimmed
        used += size + len(suffix)
    yield stored


def write_tree(data, width, entries, padding):
    counter_bits = width.bit_length()
    record_width = max(3, (max((recno for _, recno in entries), default=0).bit_length()
                           + 2 * counter_bits + 7) // 8)
    record_bits = record_width * 8 - 2 * counter_bits
    record_mask = min((1 << record_bits) - 1, NO_PAGE)
    counter_mask = (1 << counter_bits) - 1
    leaves = list(split_leaves(entries, width, record_width, padding))
    start = len(data)
    pages = len(leaves)
    level = []
    for number, chunk in enumerate(leaves):
        left = len(data) - PAGE if number else NO_PAGE
        right = len(data) + PAGE if number + 1 < pages else NO_PAGE
        offset = len(data)
        data.extend(leaf_page(chunk, record_width, record_bits, record_mask,
                              counter_bits, counter_mask, left, right, pages == 1))
        if chunk:
            level.append((*chunk[-1][:2], offset))
    if pages == 1:
        return start
    capacity = (PAGE - NODE.size) // (width + 8)
    while len(level) > 1:
        next_level = []
        for start_index in range(0, len(level), capacity):
            group = level[start_index:start_index + capacity]
            left = len(data) - PAGE if start_index else NO_PAGE
            right = len(data) + PAGE if start_index + capacity < len(level) else NO_PAGE
            offset = len(data)
            flags = ROOT if len(level) <= capacity else 0
            page = NODE.pack(flags, len(group), left, right)
            page += b"".join(key + struct.pack(">II", recno, child) for key, recno, child in group)
            data.extend(page.ljust(PAGE, b"\0"))
            next_level.append((*group[-1][:2], offset))
        level = next_level
    return level[0][2]


def leaf_page(entries, size, rec_bits, rec_mask, bits, mask, left, right, root):
    suffixes = b"".join(entry[2] for entry in reversed(entries))
    free = PAGE - NODE.size - LEAF_LAYOUT.size - len(entries) * size - len(suffixes)
    page = NODE.pack(LEAF | (ROOT if root else 0), len(entries), left, right)
    page += LEAF_LAYOUT.pack(free, rec_mask, mask, mask, rec_bits, bits, bits, size)
    for _, recno, _, common, trailing in entries:
        packed = recno | (common << rec_bits) | (trailing << (rec_bits + bits))
        page += packed.to_bytes(size, "little")
    return page + bytes(free) + suffixes


def encode_cdx(tags):
    content = bytearray(HEADER)
    directory = []
    for tag in tags:
        address = len(content)
        content.extend(bytes(HEADER))
        entries = sorted(tag.entries) if tag.descending else tag.entries
        width = tag.key.layout.length
        root = write_tree(content, width, entries, b" " if tag.key.layout.kind == "C" else b"\0")
        flags = 0x60 | int(tag.unique) | (0x04 if tag.custom else 0) | (0x08 if tag.condition else 0)
        content[address:address + HEADER] = tag_header(root, width, flags, tag.key.text,
                                                       tag.descending, tag.condition)
        directory.append((tag.name.encode("ascii").ljust(10), address))
    root = write_tree(content, 10, sorted(directory), b" ")
    content[:HEADER] = tag_header(root, 10, 0xe0)
    return content
