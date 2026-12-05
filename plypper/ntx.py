"""Clipper NTX 0x0006 and 0x0007 indexes."""

from bisect import bisect_left, bisect_right
from dataclasses import dataclass, field
from decimal import Decimal
from itertools import groupby, pairwise
from operator import itemgetter
from pathlib import Path
import struct

from .dates import ClipperDate
from .dbf import FIELD_NAME
from .numeric import NUMERIC_TYPES, number_text, rounded_number

from .storage import atomic_write


BLOCK_SIZE = 1024
SIGNATURE = 0x0006
EXTENDED_SIGNATURE = 0x0007
PARTIAL_SIGNATURE = 0x000f
HEADER = struct.Struct("<HHIIHHHHH")
KEY_EXPR_SIZE = 256
CONDITION_OFFSET = HEADER.size + KEY_EXPR_SIZE + 4
MAX_KEY_LENGTH = 256
KEY_PREFIX = struct.Struct("<II")
WORD = struct.Struct("<H")
NEGATIVE_DIGITS = bytes.maketrans(b"0123456789", b",+*)('&%$#")
POSITIVE_DIGITS = bytes.maketrans(b",+*)('&%$#", b"0123456789")
REVERSE_BYTES = bytes(range(255, -1, -1))


def descending_key(entry):
    return entry[0].translate(REVERSE_BYTES)


@dataclass(frozen=True)
class KeyLayout:
    kind: str
    length: int
    decimals: int = 0

    @classmethod
    def from_value(cls, value):
        if isinstance(value, str):
            return cls("C", min(len(value.encode("cp437")), MAX_KEY_LENGTH))
        if isinstance(value, ClipperDate):
            return cls("D", 8)
        if type(value) in NUMERIC_TYPES:
            numeric = number_text(value).strip()
            return cls("N", len(number_text(value)), len(numeric.partition(".")[2]))
        raise ValueError("An NTX expression must return a character, numeric or date key")


def key_bytes(layout, value):
    if layout.kind == "C" and isinstance(value, str):
        return value.encode("cp437")[:layout.length]
    if layout.kind == "D" and isinstance(value, ClipperDate):
        return value.dbf_text().encode("ascii")
    if layout.kind == "N" and type(value) in NUMERIC_TYPES:
        number = rounded_number(value, layout.decimals)
        data = format(number.copy_abs(), "f").encode("ascii").rjust(layout.length, b"0")
        if len(data) <= layout.length:
            return data.translate(NEGATIVE_DIGITS) if number < 0 else data
    raise ValueError(f"Invalid NTX {layout.kind} key: {value!r}")


@dataclass(frozen=True)
class KeyExpression:
    text: str
    layout: KeyLayout
    field: object = None
    evaluate: object = None

    @classmethod
    def bind(cls, text, table, compile_expression, header=None):
        text = text.strip()
        if not text or len(text.encode("cp437")) >= KEY_EXPR_SIZE:
            raise ValueError("Invalid NTX key expression length")
        if FIELD_NAME.fullmatch(text.upper()):
            field = next((field for field in table.fields if field.name == text.upper()), None)
            if field is not None:
                if field.kind not in ("C", "N", "D"):
                    raise ValueError("An NTX field key must be character, numeric or date")
                if header is not None and header != (field.length, field.decimals):
                    raise ValueError(f"NTX key layout differs from DBF field {text}")
                return cls(text, KeyLayout(field.kind, field.length, field.decimals), field=field)
        if compile_expression is None:
            raise ValueError(f"This NTX index requires a Clipper expression evaluator: {text}")
        evaluate = compile_expression(text)
        sample = table.records[0] if table.records else b" " * table.record_size
        layout = KeyLayout.from_value(evaluate(table, sample, 1))
        if header is not None:
            layout = KeyLayout(layout.kind, *header)
        if not 1 <= layout.length <= MAX_KEY_LENGTH:
            raise ValueError("An NTX key must contain 1 to 256 bytes")
        return cls(text, layout, evaluate=evaluate)

    def encode(self, value):
        return key_bytes(self.layout, value)

    def decode(self, raw):
        if self.layout.kind == "C":
            return raw.decode("cp437")
        if self.layout.kind == "D":
            return ClipperDate.from_dbf(raw)
        if raw[0] in b",+*)('&%$#":
            return Decimal("-" + raw.translate(POSITIVE_DIGITS).decode("ascii"))
        return Decimal(raw.decode("ascii"))

    def for_record(self, table, record, recno):
        if self.field is not None:
            raw = record[self.field.span]
            if self.field.kind == "C":
                return bytes(raw)
            value = self.field.decode(raw)
        else:
            value = self.evaluate(table, record, recno)
        return key_bytes(self.layout, value).ljust(self.layout.length)


@dataclass
class Index:
    path: Path
    key: KeyExpression
    entries: list[tuple[bytes, int]]
    unique: bool = False
    descending: bool = False
    partial: bool = field(default=False, kw_only=True)

    persistent = True
    depends_on_deletion = False

    @classmethod
    def from_table(cls, path, table, key, unique=False, descending=False, progress=None):
        return fill_index(cls(path, key, [], unique, descending), table, progress=progress)

    def same_key(self, left, right):
        return left == right

    def seek_match(self, candidate, query):
        return candidate.startswith(query) if self.key.layout.kind == "C" else candidate == query

    def record_key(self, table, record, recno):
        return self.key.for_record(table, record, recno)

    def depends_on(self, field):
        return self.key.field in (None, field)

    def rebuild(self, table, progress=None):
        return self.from_table(self.path, table, self.key, self.unique, self.descending, progress)

    def reload(self, table, compile_expression):
        return read_index(self.path, table, compile_expression)

    def lower_bound(self, key, recno=0):
        if self.descending:
            return bisect_left(self.entries, key.translate(REVERSE_BYTES), key=descending_key)
        return bisect_left(self.entries, (key, recno))

    def _upper_bound_descending(self, key):
        return bisect_right(self.entries, key.translate(REVERSE_BYTES), key=descending_key)

    def find_entry(self, key, recno):
        if key is None:
            return None
        start = self.lower_bound(key, recno)
        stop = self._upper_bound_descending(key) if self.descending else start + 1
        try:
            return self.entries.index((key, recno), start, stop)
        except ValueError:
            return None

    def insertion_position(self, key, recno):
        if self.descending and not self.unique:
            # Clipper appends changed keys to a duplicate group until REINDEX.
            return self._upper_bound_descending(key)
        return self.lower_bound(key, 0 if self.unique else recno)

    def serialize(self):
        return encode_index(self)

    def write(self):
        atomic_write(self.path, self.serialize())



@dataclass
class ConditionalIndex(Index):
    condition: str = ""
    predicate: object = None

    def record_key(self, table, record, recno):
        included = self.predicate(table, record, recno)
        if type(included) is not bool:
            raise ValueError("NTX FOR expression must return a logical value")
        if included:
            return self.key.for_record(table, record, recno)
        return None

    def depends_on(self, field):
        return True

    def rebuild(self, table, progress=None):
        return fill_index(type(self)(self.path, self.key, [], self.unique, self.descending,
                                     self.condition, self.predicate), table, progress=progress)


def fill_index(index, table, record_numbers=None, progress=None):
    if record_numbers is None:
        record_numbers = range(1, len(table.records) + 1)
    entries = []
    for recno in record_numbers:
        record = table.records[recno - 1]
        encoded = index.record_key(table, record, recno)
        if encoded is not None:
            entries.append((encoded, recno))
        if progress is not None and not progress(table, record, recno):
            break
    entries.sort(key=descending_key if index.descending else None)
    if index.unique:
        entries = [next(group) for _, group in groupby(entries, key=itemgetter(0))]
    index.entries = entries
    return index


def read_index(path, table, compile_expression=None):
    data = path.read_bytes()
    if len(data) < 2 * BLOCK_SIZE or len(data) % BLOCK_SIZE:
        raise ValueError(f"Invalid NTX file length: {path}")
    signature, _, root, _, item_size, key_length, decimals, capacity, half = HEADER.unpack_from(data)
    # The expression is followed by the unique flag, one reserved byte, then descending.
    flags = HEADER.size + KEY_EXPR_SIZE
    descending = data[flags + 2]
    partial = signature == PARTIAL_SIGNATURE
    condition = ""
    if signature in (EXTENDED_SIGNATURE, PARTIAL_SIGNATURE):
        condition = data[CONDITION_OFFSET:CONDITION_OFFSET + KEY_EXPR_SIZE].partition(b"\0")[0].decode("cp437")
    expected = PARTIAL_SIGNATURE if partial else EXTENDED_SIGNATURE if descending or condition else SIGNATURE
    if data[flags] not in (0, 1) or descending not in (0, 1) or signature != expected:
        raise ValueError(f"Unsupported NTX index options: {path}")
    unique = bool(data[flags])
    if (not 1 <= key_length <= MAX_KEY_LENGTH or item_size != key_length + KEY_PREFIX.size
            or capacity < 2 or half != capacity // 2
            or WORD.size + (capacity + 1) * (WORD.size + item_size) > BLOCK_SIZE
            or root == 0):
        raise ValueError(f"Invalid NTX header: {path}")
    expression = data[HEADER.size:flags].partition(b"\0")[0].decode("cp437")
    definition = KeyExpression.bind(expression, table, compile_expression, (key_length, decimals))

    slot_area = WORD.size * (capacity + 2)
    visited = set()
    records = set()

    def walk(address):
        if (address < BLOCK_SIZE or address % BLOCK_SIZE
                or address + BLOCK_SIZE > len(data) or address in visited):
            raise ValueError(f"Invalid or repeated NTX page at {address}: {path}")
        visited.add(address)
        count, = WORD.unpack_from(data, address)
        if count > capacity:
            raise ValueError(f"NTX page exceeds its capacity: {path}")
        positions = struct.unpack_from(f"<{count + 1}H", data, address + WORD.size)
        if len(set(positions)) != len(positions) or any(
            pos < slot_area or pos + item_size > BLOCK_SIZE or (pos - slot_area) % item_size
            for pos in positions
        ):
            raise ValueError(f"Invalid NTX slot table: {path}")
        for slot, offset in enumerate(positions):
            entry = address + offset
            child, recno = KEY_PREFIX.unpack_from(data, entry)
            if child:
                yield from walk(child)
            if slot == count:
                break
            if not 1 <= recno <= len(table.records) or recno in records:
                raise ValueError(f"Invalid NTX record number: {recno}")
            records.add(recno)
            key = data[entry + KEY_PREFIX.size:entry + item_size]
            if key != definition.for_record(table, table.records[recno - 1], recno):
                raise ValueError(f"NTX key differs from DBF record {recno}")
            yield key, recno

    entries = list(walk(root))
    if not unique and not partial and not condition and len(entries) != len(table.records):
        raise ValueError(f"NTX entries are incomplete: {path}")
    for left, right in pairwise(entries):
        out_of_order = left[0] < right[0] if descending else left > right
        if out_of_order or (unique and left[0] == right[0]):
            raise ValueError(f"NTX entries are incomplete or out of order: {path}")
    if condition:
        if compile_expression is None:
            raise ValueError("A conditional NTX requires a Clipper expression evaluator")
        return ConditionalIndex(path, definition, entries, unique, bool(descending),
                                condition, compile_expression(condition), partial=partial)
    return Index(path, definition, entries, unique, bool(descending), partial=partial)


def encode_index(index):
    layout, entries = index.key.layout, index.entries
    item_size = layout.length + KEY_PREFIX.size
    capacity = (BLOCK_SIZE - WORD.size) // (item_size + WORD.size) - 1
    capacity -= capacity % 2
    minimum = capacity // 2
    slot_area = WORD.size * (capacity + 2)
    blocks = [bytearray(BLOCK_SIZE)]

    def write_page(keys, children):
        page = bytearray(BLOCK_SIZE)
        WORD.pack_into(page, 0, len(keys))
        for slot in range(capacity + 1):
            offset = slot_area + slot * item_size
            WORD.pack_into(page, WORD.size * (slot + 1), offset)
        for slot, (key, recno) in enumerate(keys):
            offset = slot_area + slot * item_size
            KEY_PREFIX.pack_into(page, offset, children[slot], recno)
            page[offset + KEY_PREFIX.size:offset + item_size] = key
        KEY_PREFIX.pack_into(page, slot_area + len(keys) * item_size, children[-1], 0)
        address = len(blocks) * BLOCK_SIZE
        blocks.append(page)
        return address

    def build(start, count, height, is_root=False):
        if height == 0:
            return write_page(entries[start:start + count], [0] * (count + 1))
        # Divide the keys evenly among same-height children. Each separator is
        # a real record key stored only in the parent, as in the DOS index.
        subtree_slots = (capacity + 1) ** height
        children_count = max(
            2 if is_root else minimum + 1,
            (count + subtree_slots) // subtree_slots,
        )
        size, extra = divmod(count - children_count + 1, children_count)
        children = []
        keys = []
        for child in range(children_count):
            child_size = size + (child < extra)
            children.append(build(start, child_size, height - 1))
            start += child_size
            if child < children_count - 1:
                keys.append(entries[start])
                start += 1
        return write_page(keys, children)

    height = 0
    while len(entries) >= (capacity + 1) ** (height + 1):
        height += 1
    root = build(0, len(entries), height, is_root=True)
    header = blocks[0]
    condition = getattr(index, "condition", "").encode("cp437")
    if len(condition) >= KEY_EXPR_SIZE:
        raise ValueError("NTX FOR condition exceeds the header")
    signature = EXTENDED_SIGNATURE if index.descending or condition else SIGNATURE
    if index.partial:
        signature = PARTIAL_SIGNATURE
    HEADER.pack_into(
        header, 0, signature, 1, root, 0,
        item_size, layout.length, layout.decimals, capacity, minimum,
    )
    expression = index.key.text.encode("cp437")
    header[HEADER.size:HEADER.size + len(expression)] = expression
    header[HEADER.size + KEY_EXPR_SIZE] = int(index.unique)
    header[HEADER.size + KEY_EXPR_SIZE + 2] = int(index.descending)
    header[CONDITION_OFFSET:CONDITION_OFFSET + len(condition)] = condition
    return b"".join(blocks)
