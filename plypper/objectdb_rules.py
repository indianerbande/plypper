"""Foreign-key declarations and referential actions for ObjectDB tables."""

from .objectdb import db_error, get, table_area, table_column, table_open, table_primary
from .objectdb_index import UPPER_BYTES
from .oop_system import argument


ACTIONS = ("CASCADE", "NULLIFY", "RESTRICT")


def rule_init(vm, obj, parent=None, fields=None, child=None, on_update=None, on_delete=None, index=None, *_):
    parent, fields, child = map(argument, (parent, fields, child))
    if not hasattr(parent, "references"):
        return vm.class_error(parent, "PRIMARYKEY")
    if not hasattr(child, "foreign_keys"):
        return vm.class_error(child, "COLPOS")
    primary = table_primary(vm, parent)
    if primary is None:
        return vm.class_error(None, "KEY")
    options = [argument(on_update, ""), argument(on_delete, "")]
    options = ["RESTRICT" if action == "" else action for action in options]
    for action in options:
        if not isinstance(action, str) or action.upper() not in ACTIONS:
            return db_error(vm, 934, "Unknown referential integrity option", str(action))
    parent_columns = get(primary, "ACOLPOS")
    if not isinstance(fields, list) or not fields or any(not isinstance(name, str) for name in fields):
        return db_error(vm, 916, "Foreign key does not match primary key")
    child_columns = []
    for name in fields:
        position = table_column(vm, child, name, result="position")
        if not isinstance(position, int):
            return False
        child_columns.append(position)

    def layout(table, positions):
        columns = get(table, "ACOLUMNS")
        return [(get(columns[pos - 1], "TYPE"), get(columns[pos - 1], "WIDTH"),
                 get(columns[pos - 1], "DECS")) for pos in positions]

    if (get(parent, "ODB") is not get(child, "ODB")
            or layout(parent, parent_columns) != layout(child, child_columns)
            or len(child_columns) != len(set(child_columns))
            or any(kind not in ("C", "N", "D", "L") for kind, _, _ in layout(child, child_columns))):
        return db_error(vm, 916, "Foreign key does not match primary key")
    obj.parent, obj.child = parent, child
    obj.parent_columns, obj.child_columns = tuple(parent_columns), tuple(child_columns)
    obj.case_sensitive = get(primary, "LCASESENS")
    obj.on_update, obj.on_delete = (action.upper() for action in options)
    parent.references.append(obj)
    child.foreign_keys.append(obj)
    child.foreign_columns.update(child_columns)
    return obj


def row_value(table, row, position):
    field = table.field(position)
    raw = row[field.span]
    return table.field_value(field, raw) if raw.strip(b" ") else None


def key_values(table, row, positions):
    return tuple(row_value(table, row, pos) for pos in positions)


def comparable(rule, values):
    if rule.case_sensitive:
        return values
    return tuple(value.encode("cp437").translate(UPPER_BYTES).decode("cp437") if isinstance(value, str) else value
                 for value in values)


def related_area(vm, table):
    if table_open(vm, table):
        area = table_area(vm, table)
        area.refresh()
        return area
    db_error(vm, 910, "Unable to open table", get(table, "ALIAS"))
    return None


def check_references(vm, child, area, row):
    for rule in child.foreign_keys:
        values = key_values(area.area(), row, rule.child_columns)
        if None in values:
            continue
        parent = related_area(vm, rule.parent)
        if parent is None:
            return False
        reference = comparable(rule, values)
        if not any(record[0] != ord("*")
                   and comparable(rule, key_values(parent.area(), record, rule.parent_columns)) == reference
                   for record in parent.area().records):
            db_error(vm, 923, "Foreign key has no referent")
            return False
    return True


def dependent_rows(vm, parent, area, previous, current, *, deleting):
    """Gather edits to each matching child before moving any child cursor."""
    updates = {}
    for rule in parent.references:
        old_key = comparable(rule, key_values(area.area(), previous, rule.parent_columns))
        new_values = None if deleting else key_values(area.area(), current, rule.parent_columns)
        if None in old_key or (new_values is not None and comparable(rule, new_values) == old_key):
            continue
        child_area = related_area(vm, rule.child)
        if child_area is None:
            return None
        action = rule.on_delete if deleting else rule.on_update
        for recno, record in enumerate(child_area.area().records, 1):
            if record[0] == ord("*") or comparable(rule, key_values(child_area.area(), record, rule.child_columns)) != old_key:
                continue
            if action == "RESTRICT":
                db_error(vm, 903, "Update restricted")
                return None
            target = child_area, recno
            if target not in updates:
                updates[target] = rule.child, {}
            if action == "CASCADE" and deleting:
                updates[target] = rule.child, None
            elif updates[target][1] is not None:
                values = new_values if action == "CASCADE" else (None,) * len(rule.child_columns)
                updates[target][1].update(zip(rule.child_columns, values))
    return updates
