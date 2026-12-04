"""DBF-backed orders for ObjectDB contexts."""

from dataclasses import dataclass

from .ntx import HEADER, KEY_EXPR_SIZE, Index, KeyExpression, KeyLayout, MAX_KEY_LENGTH, key_bytes, read_index
from .numeric import NUMERIC_TYPES, number_text
from .objectdb import db_error, get
from .storage import atomic_write_group, data_path


CP437 = {char: code for code, char in enumerate(bytes(range(256)).decode("cp437"))}
UPPER_BYTES = bytes(CP437.get(char.upper(), code) for char, code in CP437.items())
DESCEND = bytes((-value) % 256 for value in range(256))


@dataclass(frozen=True)
class ColumnKey:
    field: object
    descending: bool
    case_sensitive: bool

    @property
    def expression(self):
        field = self.field
        text = field.name
        if field.kind == "C" and not self.case_sensitive:
            text = f"UPPER({text})"
        elif field.kind == "N":
            text = f"STR({text},{field.length},{field.decimals})"
        elif field.kind == "D":
            text = f"DTOS({text})"
        elif field.kind == "L":
            text = f"IF({text},'T','F')"
        return f"DESCEND({text})" if self.descending else text

    def encode(self, value, *, prefix=False):
        field = self.field
        if field.kind == "C" and isinstance(value, str):
            encoded = value.encode("cp437")[:field.length]
            if not self.case_sensitive:
                encoded = encoded.translate(UPPER_BYTES)
            if not prefix:
                encoded = encoded.ljust(field.length)
        elif field.kind == "N" and type(value) in NUMERIC_TYPES:
            encoded = number_text(value, field.length, field.decimals).encode("ascii")
        elif field.kind == "L" and isinstance(value, bool):
            encoded = b"T" if value else b"F"
        else:
            encoded = key_bytes(KeyLayout(field.kind, field.length, field.decimals), value)
        return encoded.translate(DESCEND) if self.descending else encoded


@dataclass(frozen=True)
class ColumnExpression:
    columns: tuple[ColumnKey, ...]
    field = None

    @property
    def text(self):
        return "+".join(column.expression for column in self.columns)

    @property
    def layout(self):
        return KeyLayout("C", sum(column.field.length for column in self.columns))

    def encode(self, value):
        parts = value if isinstance(value, (tuple, list)) else (value,)
        if not 1 <= len(parts) <= len(self.columns):
            raise ValueError("Invalid number of ObjectDB key columns")
        return b"".join(column.encode(part, prefix=i == len(parts))
                        for i, (column, part) in enumerate(zip(self.columns, parts), 1))

    def for_record(self, table, record, recno):
        return b"".join(column.encode(table.field_value(column.field, record[column.field.span]))
                        for column in self.columns)


@dataclass(frozen=True)
class FilteredKey:
    key: object
    condition: object
    field = None

    @property
    def layout(self):
        return self.key.layout

    @property
    def text(self):
        return self.key.text

    def encode(self, value):
        return self.key.encode(value)

    def for_record(self, table, record, recno):
        if self.condition(table, record, recno) is True:
            return self.key.for_record(table, record, recno)
        return None


class ObjectDbOrder(Index):
    persistent = False

    def rebuild(self, table, progress=None):
        index = super().rebuild(table, progress)
        index.persistent = self.persistent
        return index

    def reload(self, table, compile_expression):
        return self.rebuild(table)

    @property
    def depends_on_deletion(self):
        return not isinstance(self.key, ColumnExpression)

    def depends_on(self, field):
        if isinstance(self.key, ColumnExpression):
            return any(column.field == field for column in self.key.columns)
        return super().depends_on(field)


class ObjectDbDeletionOrder(ObjectDbOrder):
    persistent = True

    def depends_on(self, field):
        return False

    def serialize(self):
        contents = bytearray(super().serialize())
        flags = HEADER.size + KEY_EXPR_SIZE
        # The DOS deletion order carries its filter after the reserved NTX flags.
        contents[flags + 2] = 0
        contents[flags + 4:flags + 13] = b"DELETED()"
        return bytes(contents)


def deletion_order(area):
    table = area.area()
    path = data_path(table.path.with_suffix(".K01"), "")
    key = KeyExpression("RECNO()", KeyLayout("N", 7), evaluate=lambda _table, _record, recno: recno)
    filtered = FilteredKey(key, lambda _table, record, _recno: record[0] == ord("*"))
    return ObjectDbDeletionOrder.from_table(path, table, filtered, descending=True)


def known_deletion_order(raw):
    flags = HEADER.size + KEY_EXPR_SIZE
    expression = raw[HEADER.size:flags].partition(b"\0")[0]
    condition = raw[flags + 4:].partition(b"\0")[0]
    return raw.startswith(b"\x07\x00") and expression == b"RECNO()" and condition == b"DELETED()"


class UnknownOrder(ValueError):
    pass


def find_order(table, requested):
    if requested is None or requested == "" or type(requested) in NUMERIC_TYPES and requested == 0:
        return None
    for declared in get(table, "AINDICES"):
        if (requested is declared
                or isinstance(requested, str) and requested.upper() == get(declared, "ALIAS")
                or type(requested) in NUMERIC_TYPES and requested == get(declared, "NORD")):
            return declared
    raise UnknownOrder(requested.upper() if isinstance(requested, str) else "")


def build_key(area, declaration):
    key = declared_key(area, declaration)
    condition, block = get(declaration, "CFOR"), get(declaration, "BFOR")
    return FilteredKey(key, area.compile_key(condition, block)) if condition or block else key


def declared_key(area, declaration):
    table = area.area()
    positions = get(declaration, "ACOLPOS")
    expression = get(declaration, "CEXPR")
    if expression and not positions:
        return KeyExpression.bind(expression, table, area.compile_key)
    if not positions or expression:
        raise ValueError("An index requires either columns or a key expression")
    directions = get(declaration, "AORDER")
    columns = tuple(ColumnKey(table.field(position), bool(directions[i]) if i < len(directions) else False,
                              get(declaration, "LCASESENS")) for i, position in enumerate(positions))
    if any(column.field.kind not in ("C", "N", "D", "L") for column in columns):
        raise ValueError("Unsupported ObjectDB index column type")
    key = ColumnExpression(columns)
    if key.layout.length > MAX_KEY_LENGTH:
        raise ValueError(f"ObjectDB key must contain at most {MAX_KEY_LENGTH} bytes")
    return key


def order_path(area, declaration):
    return data_path(area.area().path.with_suffix(f".K{get(declaration, 'NORD'):02}"), "")


def build_order(area, declaration, key):
    # ObjectDB enforces uniqueness at write time. DOS stores all records in the NTX.
    return ObjectDbOrder.from_table(order_path(area, declaration), area.area(), key)


def attach_column_orders(area, declarations, *, repair):
    """Maintain verified DOS key files even when a context writes in natural order."""
    deleted = deletion_order(area)
    indexes, writes = [deleted], []
    if not area.read_only:
        original = deleted.path.read_bytes() if deleted.path.is_file() else None
        output = deleted.serialize()
        if original is None or known_deletion_order(original):
            if original != output:
                writes.append((deleted.path, output))
        else:
            deleted.persistent = False
    for declaration in declarations:
        if (get(declaration, "NORD") > 99 or get(declaration, "ISTEMP")
                or get(declaration, "CEXPR") or get(declaration, "CFOR") or get(declaration, "BFOR")):
            continue
        try:
            key = build_key(area, declaration)
        except ValueError:
            continue
        if len(key.text.encode("cp437")) >= KEY_EXPR_SIZE:
            continue
        index = build_order(area, declaration, key)
        indexes.append(index)
        existing = None
        if index.path.is_file():
            flags = HEADER.size + KEY_EXPR_SIZE
            with index.path.open("rb") as stream:
                header = stream.read(flags + 5)
            expression = header[HEADER.size:flags].partition(b"\0")[0]
            if (header[:2] != b"\x06\x00" or expression != key.text.encode("cp437")
                    or header[flags + 4:flags + 5] != b"\0"):
                continue

            def evaluate(_expression):
                def key_text(table, record, recno):
                    return key.for_record(table, record, recno).decode("cp437")
                return key_text

            try:
                existing = read_index(index.path, area.area(), evaluate)
            except ValueError:
                pass
        index.persistent = True
        if not area.read_only and (existing is None or existing.unique or existing.entries != index.entries):
            writes.append((index.path, index.serialize()))
    if writes:
        if repair:
            atomic_write_group(writes)
        else:
            area.dirty_indexes.update(path for path, _ in writes)
    area.indexes.extend(indexes)


def activate_order(vm, area, declaration):
    if declaration is None:
        if area.order:
            area.set_order(0)
        return True
    path = order_path(area, declaration)
    for number, index in enumerate(area.indexes, 1):
        if index.path == path and isinstance(index, ObjectDbOrder):
            if area.order != number:
                area.set_order(number)
            return True
    try:
        index = build_order(area, declaration, build_key(area, declaration))
    except ValueError as error:
        db_error(vm, 908, str(error), get(declaration, "ALIAS"))
        return False
    area.indexes.append(index)
    area.set_order(len(area.indexes))
    return True

def search_key(index, value):
    key = index.key.key if isinstance(index.key, FilteredKey) else index.key
    if isinstance(key, ColumnExpression):
        return value
    if isinstance(value, (list, tuple)) and len(value) == 1:
        return value[0]
    return value
