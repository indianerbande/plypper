"""Read and write the 512-byte NDX pages used by Clipper's DBFNDX driver."""

from dataclasses import dataclass
from decimal import Decimal
from itertools import pairwise
import struct

from .cdx import ordered_double
from .dates import ClipperDate
from .ntx import Index, KeyExpression, KeyLayout
from .numeric import NUMERIC_TYPES


PAGE = 512
HEADER = struct.Struct("<II4xHHHIBB")
WORD = struct.Struct("<I")
ITEM = struct.Struct("<II")
DISK_DOUBLE = struct.Struct("<d")
SIGN = 1 << 63
MAX_KEY_LENGTH = 256


def item_size(width):
    return ITEM.size + (width + 3) // 4 * 4


def page_capacity(width):
    return (PAGE - 2 * WORD.size) // item_size(width)


@dataclass(frozen=True)
class NdxKey(KeyExpression):
    @classmethod
    def bind(cls, text, table, compile_expression, header=None):
        text = text.strip()
        if not text or len(text.encode("cp437")) >= PAGE - HEADER.size:
            raise ValueError("Invalid NDX key expression length")
        field = next((field for field in table.fields if field.name == text.upper()), None)
        evaluate = None
        if field is not None:
            kind = field.kind
            width = field.length if kind == "C" else 8
        else:
            if compile_expression is None:
                raise ValueError(f"This NDX index requires a Clipper expression evaluator: {text}")
            evaluate = compile_expression(text)
            sample = table.records[0] if table.records else b" " * table.record_size
            value = evaluate(table, sample, 1)
            if isinstance(value, str):
                kind = "C"
                width = header[0] if header else min(len(value.encode("cp437")), MAX_KEY_LENGTH)
            elif isinstance(value, ClipperDate):
                kind, width = "D", 8
            elif type(value) in NUMERIC_TYPES:
                kind, width = "N", 8
            else:
                raise ValueError("An NDX expression must return a character, numeric or date key")
        if kind not in ("C", "N", "D") or not 1 <= width <= MAX_KEY_LENGTH:
            raise ValueError("Unsupported NDX key layout")
        if header is not None and header != (width, int(kind != "C")):
            raise ValueError("NDX key layout differs from its expression")
        return cls(text, KeyLayout(kind, width), field, evaluate)

    def encode(self, value):
        kind = self.layout.kind
        if kind == "C" and isinstance(value, str):
            return value.encode("cp437")[:self.layout.length]
        if kind == "D" and isinstance(value, ClipperDate):
            return ordered_double(value.julian)
        if kind == "N" and type(value) in NUMERIC_TYPES:
            return ordered_double(value)
        raise ValueError(f"Invalid NDX {kind} key: {value!r}")

    def for_record(self, table, record, recno):
        if self.field is None:
            value = self.evaluate(table, record, recno)
        else:
            raw = record[self.field.span]
            if self.layout.kind == "C":
                return bytes(raw)
            value = self.field.decode(raw)
        return self.encode(value).ljust(self.layout.length)

    def from_disk(self, raw):
        if self.layout.kind == "C":
            return raw
        value, = DISK_DOUBLE.unpack(raw)
        return ordered_double(value)

    def decode(self, key):
        if self.layout.kind == "C":
            return key.decode("cp437")
        value, = DISK_DOUBLE.unpack(self.to_disk(key))
        return ClipperDate(int(value)) if self.layout.kind == "D" else Decimal(str(value))

    def to_disk(self, key):
        if self.layout.kind == "C":
            return key
        bits = int.from_bytes(key, "big")
        bits ^= SIGN if bits & SIGN else (SIGN << 1) - 1
        return bits.to_bytes(DISK_DOUBLE.size, "little")


@dataclass
class NdxIndex(Index):
    def reload(self, table, compile_expression):
        return read_ndx(self.path, table, compile_expression)

    def serialize(self):
        return encode_ndx(self)


def read_ndx(path, table, compile_expression=None):
    data = path.read_bytes()
    if len(data) < 2 * PAGE or len(data) % PAGE:
        raise ValueError(f"Invalid NDX file length: {path}")
    root, total, width, capacity, kind, stride, _, unique = HEADER.unpack_from(data)
    if (total != len(data) // PAGE or not 0 < root < total or not 1 <= width <= MAX_KEY_LENGTH
            or stride != item_size(width) or not 1 <= capacity <= page_capacity(width)
            or kind not in (0, 1) or unique not in (0, 1)):
        raise ValueError(f"Invalid NDX header: {path}")
    expression, separator, _ = data[HEADER.size:PAGE].partition(b"\0")
    if not separator:
        raise ValueError(f"Invalid NDX expression: {path}")
    key = NdxKey.bind(expression.decode("cp437"), table, compile_expression, (width, kind))

    pages, records, entries = set(), set(), []
    pending = [root]
    while pending:
        page = pending.pop()
        if not 0 < page < total or page in pages:
            raise ValueError(f"Invalid or repeated NDX page {page}: {path}")
        pages.add(page)
        begin = page * PAGE
        count, = WORD.unpack_from(data, begin)
        if count > capacity:
            raise ValueError(f"NDX page exceeds its capacity: {path}")
        offset = begin + WORD.size
        rightmost, = WORD.unpack_from(data, offset + count * stride)
        if rightmost:
            children = [WORD.unpack_from(data, offset + i * stride)[0] for i in range(count)]
            pending.extend(reversed([*children, rightmost]))
            continue
        for i in range(count):
            start = offset + i * stride
            child, recno = ITEM.unpack_from(data, start)
            if child or not 1 <= recno <= len(table.records) or recno in records:
                raise ValueError(f"Invalid NDX leaf entry: {path}")
            records.add(recno)
            start += ITEM.size
            value = key.from_disk(data[start:start + width])
            if value != key.for_record(table, table.records[recno - 1], recno):
                raise ValueError(f"NDX key differs from DBF record {recno}: {path}")
            entries.append((value, recno))

    if not unique and len(entries) != len(table.records):
        raise ValueError(f"NDX entries are incomplete: {path}")
    if any(left > right or (unique and left[0] == right[0]) for left, right in pairwise(entries)):
        raise ValueError(f"NDX entries are out of order: {path}")
    return NdxIndex(path, key, entries, bool(unique))


def batches(items, capacity):
    groups = max(1, (len(items) + capacity - 1) // capacity)
    size, extra = divmod(len(items), groups)
    begin = 0
    for i in range(groups):
        end = begin + size + (i < extra)
        yield items[begin:end]
        begin = end


def encode_ndx(index):
    key = index.key
    width = key.layout.length
    stride, capacity = item_size(width), page_capacity(width)
    pages = [bytearray(PAGE)]

    def page(items, rightmost=0):
        data = bytearray(PAGE)
        WORD.pack_into(data, 0, len(items))
        for i, (child, recno, value) in enumerate(items):
            offset = WORD.size + i * stride
            ITEM.pack_into(data, offset, child, recno)
            data[offset + ITEM.size:offset + ITEM.size + width] = key.to_disk(value)
        WORD.pack_into(data, WORD.size + len(items) * stride, rightmost)
        pages.append(data)
        return len(pages) - 1

    nodes = []
    for entries in batches(index.entries, capacity):
        leaf = page([(0, recno, value) for value, recno in entries])
        nodes.append((leaf, entries[-1][0] if entries else None))
    while len(nodes) > 1:
        parents = []
        for children in batches(nodes, capacity + 1):
            last, highest = children[-1]
            parent = page([(child, 0, value) for child, value in children[:-1]], last)
            parents.append((parent, highest))
        nodes = parents

    header = pages[0]
    HEADER.pack_into(header, 0, nodes[0][0], len(pages), width, capacity,
                     int(key.layout.kind != "C"), stride, 0, int(index.unique))
    expression = key.text.encode("cp437")
    header[HEADER.size:HEADER.size + len(expression)] = expression
    return b"".join(pages)
