"""ObjectDB contexts and buffered field updates."""

from dataclasses import replace
from functools import partial

from .numeric import NUMERIC_TYPES
from .objectdb import db_error, flush_areas, get, restore_table, table_area, table_open, table_primary, table_snapshot, update
from .objectdb_concurrency import WriterBusy
from .objectdb_index import UnknownOrder, activate_order, build_key, find_order, search_key
from .objectdb_rules import check_references, dependent_rows, row_value
from .oop import OopObject
from .oop_system import argument


class ContextCell(OopObject):
    properties = {"VALUE": "value", "ISNULL": "is_null"}

    def __init__(self, vm, context, name):
        self.vm, self.context, self.name = vm, context, name

    @property
    def value(self):
        return field_value(self.vm, self.context, self.name)

    @value.setter
    def value(self, value):
        field_value(self.vm, self.context, self.name, value, write=True)

    @property
    def is_null(self):
        return self.value is None


class ContextFields(OopObject):
    def __init__(self, vm, context, columns):
        self.cells = {get(column, "NAME"): ContextCell(vm, context, get(column, "NAME")) for column in columns}

    def get(self, name):
        return self.cells[name]


def context_area(vm, obj):
    if get(obj, "LINVALID"):
        db_error(vm, 933, "The context is empty")
        return None
    table = get(obj, "OTABLE")
    if not table_open(vm, table):
        db_error(vm, 958, "The database is not connected")
        return None
    area = table_area(vm, table)
    return area if activate_order(vm, area, get(obj, "OINDEX")) else None


def context_init(vm, obj, table=None, index=None, no_autoload=None, *_):
    table, index = argument(table), argument(index)
    try:
        order = find_order(table, index)
    except UnknownOrder as error:
        return db_error(vm, 905, "Index does not exist", str(error))
    update(obj, OTABLE=table, OINDEX=order, RECNO=0, FOUND=False, LLOADED=False, LINVALID=False,
           POS=0, ATEOF=True, ATBOF=True)
    update(obj, FLDS=ContextFields(vm, obj, get(table, "ACOLUMNS")))
    obj.pending = {}
    obj.record_image = None
    if argument(no_autoload) is True:
        return obj
    return move(vm, obj, operation="go_top")


def field_value(vm, obj, field=None, value=None, *_, write=False):
    key = argument(field)
    columns = get(get(obj, "OTABLE"), "ACOLUMNS")
    if type(key) in NUMERIC_TYPES and 1 <= int(key) <= len(columns):
        key = get(columns[int(key) - 1], "NAME")
    if not isinstance(key, str):
        return db_error(vm, 907, "Column name does not exist")
    key = key.upper()
    if not any(get(column, "NAME") == key for column in columns):
        return db_error(vm, 907, "Column name does not exist", key)
    if write:
        obj.pending[key] = argument(value)
    return obj.pending.get(key)


def load(vm, obj, *_):
    area = context_area(vm, obj)
    if area is None:
        return obj
    with area.consistent_view():
        record = get(obj, "RECNO")
        valid = record > 0 and not get(obj, "ATEOF")
        if valid:
            area.go_to(record)
            valid = not area.eof()
        table = get(obj, "OTABLE")
        physical = area.area()
        row = physical.records[record - 1] if valid else None
        obj.pending = {}
        for position, column in enumerate(get(table, "ACOLUMNS"), 1):
            value = None
            if row is not None:
                field = physical.field(position)
                value = (row_value(physical, row, position) if position in table.foreign_columns
                         else physical.field_value(field, row[field.span]))
            obj.pending[get(column, "NAME")] = value
        obj.record_image = record_image(area, row) if valid else None
        update(obj, LLOADED=valid)
    return obj


def record_image(area, row):
    table = area.area()
    memos = tuple(table.field_value(field, row[field.span]) for field in table.fields if field.kind == "M")
    return bytes(row), memos


def move(vm, obj, amount=None, *_, operation):
    area = context_area(vm, obj)
    if area is None:
        return obj
    amount = argument(amount, 1)
    if operation in ("skip", "go_to") and type(amount) not in NUMERIC_TYPES:
        return vm.signal_error(operation.upper(), 1089, [amount])
    with area.consistent_view():
        if operation == "skip":
            area.go_to(area.lastrec() + 1 if get(obj, "ATEOF") else get(obj, "RECNO"))
        args = (int(amount),) if operation in ("skip", "go_to") else ()
        getattr(area, operation)(*args)
        return capture_position(vm, obj, area)



def capture_position(vm, obj, area):
    update(obj, RECNO=area.recno(), POS=area.position + 1, FOUND=area.found_key(),
           ATEOF=area.eof(), ATBOF=area.bof())
    return load(vm, obj)


def set_index(vm, obj, requested=None, *_):
    table = get(obj, "OTABLE")
    try:
        order = find_order(table, argument(requested))
    except UnknownOrder as error:
        return db_error(vm, 905, "Index does not exist", str(error))
    area = context_area(vm, obj)
    if area is None:
        return obj
    with area.consistent_view():
        if activate_order(vm, area, order):
            update(obj, OINDEX=order, FOUND=False)
            if get(obj, "RECNO"):
                area.go_to(area.lastrec() + 1 if get(obj, "ATEOF") else get(obj, "RECNO"))
            else:
                area.go_top()
            capture_position(vm, obj, area)
    return obj


def seek(vm, obj, key=None, soft=None, *_):
    area = context_area(vm, obj)
    if area is None:
        return False
    if area.index is None:
        return db_error(vm, 905, "Index does not exist")
    with area.consistent_view():
        try:
            found = area.seek(search_key(area.index, argument(key)), argument(soft, vm.work_areas.softseek))
        except ValueError:
            return db_error(vm, 931, "Invalid ObjectDB search key")
        capture_position(vm, obj, area)
        return found


def new_record(vm, obj, *_):
    update(obj, RECNO=0, POS=0, LLOADED=False, FOUND=False, ATEOF=True, ATBOF=True)
    obj.pending.clear()
    obj.record_image = None
    return obj


def check_unique_keys(vm, obj, area, working_table, candidate, recno):
    table = area.area()
    primary = table_primary(vm, obj)
    if primary is not None and any(row_value(table, candidate, position) is None
                                  for position in get(primary, "ACOLPOS")):
        db_error(vm, 911, "Null or duplicate primary key")
        return False
    for declaration in get(obj, "AINDICES"):
        if not get(declaration, "LUNIQUE"):
            continue
        try:
            key = build_key(area, declaration)
        except ValueError as error:
            db_error(vm, 908, str(error), get(declaration, "ALIAS"))
            return False
        wanted = key.for_record(working_table, candidate, recno)
        if wanted is None:
            continue
        for position, row in enumerate(table.records, 1):
            if position != recno and row[0] != ord("*") and key.for_record(table, row, position) == wanted:
                code, message = ((911, "Null or duplicate primary key") if declaration is primary
                                 else (926, "Action would violate unique index"))
                db_error(vm, code, message, get(declaration, "ALIAS"))
                return False
    return True


class RecordWrite:
    def __init__(self, vm, owner, transactional):
        self.vm, self.owner, self.transactional = vm, owner, transactional
        self.snapshots = {}
        self.touched = {}
        self.active = set()
        self.locks = set()

    def prepare(self, table, area):
        vm = self.vm
        if area.read_only or (get(self.owner, "INPROCESS") and bool(get(table, "TRANSACT")) != self.transactional):
            db_error(vm, 952, "Unable to secure update access", get(table, "ALIAS"))
            return False
        if area not in self.locks and area not in self.owner.transaction_areas:
            if not area.lock_table():
                db_error(vm, 952, "Unable to secure update access", get(table, "ALIAS"))
                return False
            self.locks.add(area)
            area.defer_flush = self.transactional
        return True

    def apply(self, table, area, recno, values, operation):
        vm = self.vm
        if not self.prepare(table, area):
            return False
        deleting = operation == "delete"
        inserting = operation == "append"
        physical = area.writable_table()
        before = None if inserting else physical.records[recno - 1]
        if before is not None and before[0] == ord("*") and deleting:
            return True
        candidate = bytearray(b" " * physical.record_size) if inserting else before.copy()
        changed_fields = []
        working_table = physical
        if deleting:
            candidate[0] = ord("*")
        for position, value in values.items():
            field = physical.field(position)
            column = get(table, "ACOLUMNS")[position - 1]
            if value is None:
                if get(column, "NOTNULL"):
                    db_error(vm, 925, "Column cannot be null", field.name)
                    return False
                if position in table.foreign_columns:
                    candidate[field.span] = b" " * field.length
                    changed_fields.append(field)
                    continue
                value = physical.field_value(field, b" " * field.length)
            if field.kind == "M" and working_table is physical:
                working_table = replace(physical, memo=replace(physical.memo, data=physical.memo.data.copy()))
            try:
                candidate[field.span] = working_table.field_bytes(field, value, candidate[field.span])
            except (TypeError, ValueError):
                db_error(vm, 931, "Type mismatch in column", field.name)
                return False
            changed_fields.append(field)
        if not deleting and not check_unique_keys(vm, table, area, working_table, candidate, recno):
            return False
        previous = None if before is None else before.copy()
        if area not in self.snapshots:
            self.snapshots[area] = table_snapshot(area)
        if inserting:
            physical.memo = working_table.memo
            position, off_order = area.insert_record(physical, candidate, unlock_all=True)
            area.move_to(position, off_order=off_order)
        else:
            area.go_to(recno)
            area.require_record_lock(recno)
            if deleting:
                indexes = [index for index in area.indexes if index.depends_on_deletion]
            else:
                indexes = [index for index in area.indexes if any(index.depends_on(field) for field in changed_fields)]
            area.replace_record(physical, working_table, before, candidate, recno, indexes)
        self.touched[area, recno] = table

        if before is not None:
            return self.propagate(table, area, recno, previous, candidate, deleting)
        return True

    def propagate(self, table, area, recno, previous, candidate, deleting):
        updates = dependent_rows(self.vm, table, area, previous, candidate, deleting=deleting)
        if updates is None:
            return False
        target = area, recno
        if updates and target in self.active:
            db_error(self.vm, 954, "Circular relationship detected")
            return False
        if not updates:
            return True
        self.active.add(target)
        try:
            for (child_area, child_recno), (child, changes) in updates.items():
                if child_area.area().records[child_recno - 1][0] == ord("*"):
                    continue
                action = "delete" if changes is None else "update"
                if not self.apply(child, child_area, child_recno, changes or {}, action):
                    return False
        finally:
            self.active.remove(target)
        return True

    def finish(self):
        for (area, recno), table in self.touched.items():
            row = area.area().records[recno - 1]
            if row[0] != ord("*") and not check_references(self.vm, table, area, row):
                return False
        if self.transactional:
            changes = get(self.owner, "TXCHANGES")
            for area, snapshot in self.snapshots.items():
                changes.setdefault(area, snapshot)
            retained = self.locks.intersection(self.snapshots)
            self.owner.transaction_areas.update(retained)
            self.locks.difference_update(retained)
        else:
            flush_areas(self.owner, self.snapshots)
        return True

    def rollback(self):
        for area, snapshot in self.snapshots.items():
            restore_table(area, snapshot)


    def close(self):
        for area in self.locks:
            area.defer_flush = False
            area.unlock()


def context_commit_record(vm, obj, *_, operation):
    table = get(obj, "OTABLE")
    owner = get(table, "ODB")
    if not get(owner, "CONNECTED"):
        db_error(vm, 958, "The database is not connected")
        return False
    try:
        with owner.concurrency.write():
            return write_context(vm, obj, table, owner, operation)
    except WriterBusy:
        db_error(vm, 952, "Unable to secure update access", get(table, "ALIAS"))
        return False


def write_context(vm, obj, table, owner, operation):
    area = context_area(vm, obj)
    if area is None:
        return False
    write = RecordWrite(vm, owner, bool(get(table, "TRANSACT") and get(owner, "INPROCESS")))
    success = False
    try:
        if not write.prepare(table, area):
            return False
        if operation == "append":
            record = area.lastrec() + 1
        else:
            record = get(obj, "RECNO")
            area.go_to(record)
            if get(obj, "ATEOF") or area.eof():
                return db_error(vm, 933, "The context is empty")
            row = area.area().records[record - 1]
            if area.shared and obj.record_image != record_image(area, row):
                db_error(vm, 901, "Someone else has already changed the record", get(table, "ALIAS"))
                return False
        values = {} if operation == "delete" else {
            position: obj.pending.get(get(column, "NAME"))
            for position, column in enumerate(get(table, "ACOLUMNS"), 1)
        }
        success = write.apply(table, area, record, values, operation) and write.finish()
    finally:
        try:
            if not success:
                write.rollback()
        finally:
            write.close()
    if success:
        with area.consistent_view():
            area.go_to(record)
            capture_position(vm, obj, area)
    return success


def count_records(vm, obj, *_):
    area = context_area(vm, obj)
    if area is None:
        return 0
    with area.consistent_view():
        return area.record_count()


def context_end(vm, obj, *_, field):
    return get(obj, field)


def destroy(vm, obj, *_):
    update(obj, LINVALID=True, LLOADED=False)
    obj.pending.clear()
    return obj


FIELDS = ("OTABLE", "OINDEX", "RECNO", "POS", "FOUND", "FLDS", "LLOADED", "LINVALID", "ATEOF", "ATBOF")
METHODS = {
    "INIT": context_init, "FLDGET": field_value, "FLDPUT": partial(field_value, write=True),
    "GOTOP": partial(move, operation="go_top"), "GOBOTTOM": partial(move, operation="go_bottom"),
    "GOTO": partial(move, operation="go_to"), "MOVETO": partial(move, operation="go_to"),
    "SKIP": partial(move, operation="skip"), "SETINDEX": set_index, "SEEK": seek, "LOADREC": load, "REFRESH": load, "NEWREC": new_record,
    "ADDREC": partial(context_commit_record, operation="append"),
    "PUTREC": partial(context_commit_record, operation="update"),
    "DELREC": partial(context_commit_record, operation="delete"),
    "NUMRECS": count_records, "EOF": partial(context_end, field="ATEOF"),
    "BOF": partial(context_end, field="ATBOF"), "DESTROY": destroy,
}
