"""Class(y) objects for the ObjectDB data dictionary."""

from contextlib import ExitStack
from functools import partial
from math import isfinite
import struct
from pathlib import PureWindowsPath

from .classy import ClassDefinition, variable_slot, variable_storage
from .locking import TableLockedError
from .numeric import FormattedNumber, NUMERIC_TYPES
from .oop_system import argument
from .objectdb_users import add_user, authenticate
from .storage import FilePaths, data_path


def get(owner, name):
    declaration, _, _, _ = (owner.resolve_class_member(name) if isinstance(owner, ClassDefinition)
                             else owner.definition.resolve(name))
    return variable_storage(owner, declaration, name)[variable_slot(owner, declaration, name)]


def update(owner, **values):
    for name, value in values.items():
        declaration, _, _, _ = (owner.resolve_class_member(name) if isinstance(owner, ClassDefinition)
                                 else owner.definition.resolve(name))
        variable_storage(owner, declaration, name)[variable_slot(owner, declaration, name)] = value


def methods(entries):
    bindings = {name: (operation, "EXPORT") for name, operation in entries.items()}
    for name in entries:
        bindings.setdefault(name[:10], bindings[name])
    return bindings


def factory(vm, *_, name, fields=(), entries=None, class_fields=(), class_entries=None):
    key = "@OBJECTDB:" + name.upper()
    if key not in vm.classes:
        metaclass = ClassDefinition(name + " class", (vm.class_metaclass,), {}, {},
                                    handle=vm.next_class_handle)
        vm.classes[key] = ClassDefinition(
            name, (vm.classy_object,), dict.fromkeys(fields, "EXPORT"), methods(entries or {}),
            dict.fromkeys(class_fields, "EXPORT"), methods(class_entries or {}), metaclass,
            handle=vm.next_class_handle + 1,
        )
        vm.next_class_handle += 2
    return vm.classes[key]


def db_error(vm, subcode, description, operation=""):
    from .runtime import ClipperError

    return vm.eval(vm.error_handler, ClipperError(SUBSYSTEM="ObjectDB", SUBCODE=subcode,
                                                  DESCRIPTION=description, OPERATION=operation, SEVERITY=2))


def db_define(vm, obj, name=None, db_path=None, log_path=None, check=None, on_update=None, index=None, *_):
    name = argument(name)
    if not isinstance(name, str):
        return vm.signal_error("UPPER", 1102, [name])
    index = argument(index) or OBJECTDB_FUNCTIONS["NTXINDEX"](vm)
    if isinstance(index, ClassDefinition) and index.name.upper() in ("CMXINDEX", "SIXINDEX"):
        return db_error(vm, 910, "Unsupported ObjectDB index driver", index.name)
    if get(obj, "CONNECTED") is True:
        return db_error(vm, 960, "Cannot set variable while database is open")
    update(obj, NAME=name.upper(), DBPATH=argument(db_path), LOGPATH=argument(log_path, ""),
           TESTSTRUCT=argument(check, False), BONUPDATE=argument(on_update), INDEXCLASS=argument(index),
           ALWAYSCOMMIT=True, LIMPLICIT=False, NTIMEOUT=30, MULTIUSER=True, RECYCLE=True,
           AUTOALTER=False, INPROCESS=False, SYSROLLBACK=False, ATABLES=[], CONNECTED=False,
           ASAVEPOINTS=[])
    return obj


def db_state(vm, obj, *_, field, default=None):
    value = get(obj, field)
    return default if value is None else value


def db_transaction_active(vm, obj, *_):
    value = get(obj, "INPROCESS")
    if type(value) is not bool:
        return vm.signal_error("conditional", 1066, [value], substitute=False)
    return value


def db_top_table(vm, obj, *_):
    tables = get(obj, "ATABLES") or []
    return tables[-1] if tables else None


def db_table(vm, obj, name=None, *_):
    name = argument(name)
    tables = get(obj, "ATABLES") or []
    if isinstance(name, str):
        key = name.upper()
        for table in tables:
            if key in (get(table, "ALIAS"), get(table, "FILENAME")):
                return table
    elif type(name) in NUMERIC_TYPES and 1 <= int(name) <= len(tables):
        return tables[int(name) - 1]
    return db_error(vm, 949, "Table does not exist", name.upper() if isinstance(name, str) else "")


def db_logon(vm, obj, user=None, password=None, *_):
    from .objectdb_login import finish_logon

    if getattr(obj, "user_lease", None) is not None:
        return db_error(vm, 930, "User is already logged on")
    session = authenticate(get(obj, "DBPATH"), argument(user), argument(password))
    if session is None:
        return False

    obj.user_lease = session
    accepted = False
    try:
        accepted = finish_logon(vm, obj, session)
        return accepted
    finally:
        if not accepted:
            session.close()
            obj.user_lease = None


def db_logoff(vm, obj, *_):
    if get(obj, "CONNECTED") is True:
        db_close(vm, obj)
    lease = getattr(obj, "user_lease", None)
    if lease is not None:
        lease.close()
        obj.user_lease = None
    return obj


def db_open(vm, obj, *_):
    from .objectdb_concurrency import ObjectDbConcurrency

    if getattr(obj, "user_lease", None) is None:
        return db_error(vm, 917, "No one is logged on")
    if get(obj, "CONNECTED") is not True:
        obj.concurrency = ObjectDbConcurrency(obj)
        obj.transaction_areas = set()
        try:
            with obj.concurrency.view():
                pass
        except (ValueError, OSError) as error:
            return db_error(vm, 913, "Error on rollback", str(error))
    update(obj, CONNECTED=True)
    return obj



def transaction_flag(obj, active):
    session = getattr(obj, "user_lease", None)
    if session is not None:
        session.transaction_flag(active)


def table_snapshot(area):
    table = area.area()
    entries = [(index, list(index.entries)) for index in area.indexes]
    memo = table.memo
    memo_data = None if memo is None else (memo.data.copy(), memo.dirty)
    return ([row.copy() for row in table.records], memo_data, entries, area.dirty_indexes.copy(), area.dirty)


def restore_table(area, snapshot):
    rows, memo_data, entries, dirty_indexes, dirty = snapshot
    record = area.recno()
    table = area.area()
    table.records = [row.copy() for row in rows]
    if memo_data is not None:
        data, memo_dirty = memo_data
        table.memo.data, table.memo.dirty = data.copy(), memo_dirty
    saved = {id(index): records for index, records in entries}
    for index in area.indexes:
        if id(index) in saved:
            index.entries = saved[id(index)].copy()
        elif not index.persistent:
            # A context can activate a derived order after a savepoint was captured.
            index.entries = index.rebuild(table).entries
    area.dirty_indexes, area.dirty = dirty_indexes.copy(), dirty
    area.go_to(record)



def db_begin(vm, obj, *_):
    from .objectdb_concurrency import WriterBusy

    if not get(obj, "CONNECTED"):
        return db_error(vm, 958, "The database is not connected")
    if not get(obj, "INPROCESS"):
        try:
            obj.concurrency.begin_write()
        except WriterBusy:
            db_error(vm, 952, "Unable to secure update access", get(obj, "NAME"))
            return False
        try:
            transaction_flag(obj, True)
        except BaseException:
            obj.concurrency.end_write()
            raise
        update(obj, INPROCESS=True, SYSROLLBACK=False, ASAVEPOINTS=[], TXCHANGES={})
    return obj



def db_save(vm, obj, name=None, *_):
    if not db_transaction_active(vm, obj):
        return obj
    name = argument(name)
    if not isinstance(name, str):
        return vm.signal_error("UPPER", 1102, [name])
    changes = get(obj, "TXCHANGES")
    get(obj, "ASAVEPOINTS").append((name.upper(), {area: table_snapshot(area) for area in changes}))
    return obj


def flush_areas(database, areas, *, receipt=None):
    from .objectdb_recovery import write_objectdb_group
    from .storage import atomic_write

    areas = [area for area in areas if area.dirty]
    if not areas and receipt is None:
        return
    with database.concurrency.view(exclusive=True), ExitStack() as locks:
        for area in sorted(areas, key=lambda member: member.area().path):
            locks.enter_context(area.locks.serialize("write"))
        if not areas:
            atomic_write(*receipt)
        elif len(areas) == 1 and receipt is None:
            areas[0].flush(force=True)
        else:
            files = []
            for area in areas:
                files.extend(area.index_writes(area.indexes, area.dirty_indexes))
                files.extend(area.area().pending_files())
            if receipt is not None:
                files.append(receipt)
            write_objectdb_group(database, files)
            for area in areas:
                area.dirty = False
                area.dirty_indexes.clear()
                area.file_version = area.disk_version(area.area().path)
                if area.area().memo is not None:
                    area.area().memo.dirty = False


def end_transaction(obj, *, keep_active=False):
    update(obj, INPROCESS=False, ASAVEPOINTS=[], TXCHANGES={})
    try:
        transaction_flag(obj, keep_active)
    finally:
        for area in obj.transaction_areas:
            area.defer_flush = False
            area.unlock()
        obj.transaction_areas.clear()
        obj.concurrency.end_write()



def db_commit(vm, obj, *_, receipt=None):
    if not db_transaction_active(vm, obj):
        return False
    flush_areas(obj, get(obj, "TXCHANGES"), receipt=receipt)
    end_transaction(obj)
    return True


def db_rollback(vm, obj, name=None, *_, keep_active=False):
    name = argument(name)
    if get(obj, "INPROCESS") is not True:
        return obj
    changes = get(obj, "TXCHANGES")
    if name is None:
        for area, snapshot in changes.items():
            restore_table(area, snapshot)
        end_transaction(obj, keep_active=keep_active)
    elif isinstance(name, str):
        points = get(obj, "ASAVEPOINTS")
        key = name.upper()
        position = next((i for i in range(len(points) - 1, -1, -1) if points[i][0] == key), None)
        if position is not None:
            snapshots = points[position][1]
            for area, original in changes.items():
                restore_table(area, snapshots.get(area, original))
            del points[position + 1:]

    return obj


def release_user(vm):
    database = vm.classes.get("@OBJECTDB:DB")
    if database is not None:
        db_logoff(vm, database)


def db_close(vm, obj, *_):
    db_rollback(vm, obj)
    for table in get(obj, "ATABLES") or []:
        table_close(vm, table)
    update(obj, CONNECTED=False)
    return obj


def table_init(vm, obj, database=None, name=None, alias=None, description=None, transact=None,
               singleton=None, readonly=None, path=None, *_):
    database, name, alias, description, path = map(argument, (database, name, alias, description, path))
    if not isinstance(name, str):
        return vm.signal_error("UPPER", 1102, [name])
    alias = name if alias in (None, "") else alias
    if not isinstance(alias, str):
        return vm.signal_error("UPPER", 1102, [alias])
    alias = alias.upper()
    tables = get(database, "ATABLES")
    if tables is None:
        tables = []
        update(database, ATABLES=tables)
    if any(get(table, "ALIAS") == alias for table in tables):
        return db_error(vm, 948, "Alias is already in use")
    update(obj, ODB=database, FILENAME=name.upper(), ALIAS=alias, DESC=description,
           TRANSACT=argument(transact, True), SINGLETON=argument(singleton, False),
           READONLY=argument(readonly, False), TABPATH=path, ACOLUMNS=[], APCOLUMNS=[], AINDICES=[],
           AREA=None, ENGAGED=False, NPRIKEY=None)
    obj.references, obj.foreign_keys = [], []
    obj.foreign_columns = set()
    tables.append(obj)
    return obj


def table_column(vm, obj, subject=None, *_, result):
    columns = get(obj, "ACOLUMNS")
    subject = argument(subject)
    if not isinstance(subject, str):
        return vm.signal_error("UPPER", 1102, [subject])
    key = subject.upper()
    for i, column in enumerate(columns, 1):
        if get(column, "NAME") == key:
            return column if result == "column" else i
    return db_error(vm, 907, "Column name does not exist", key)


def table_count(vm, obj, *_, field):
    return len(get(obj, field) or ())


def table_path(vm, obj, *_):
    path = get(obj, "TABPATH") or get(get(obj, "ODB"), "DBPATH")
    return str(PureWindowsPath(path)) if path else ""


def table_area(vm, obj):
    area = vm.work_areas.areas.get(get(obj, "AREA"))
    if area is not None and area.table is not None and area.alias == get(obj, "ALIAS"):
        if area.table.path.resolve() == table_file(obj).resolve():
            return area
    return None


def table_file(obj):
    directory = get(obj, "TABPATH") or get(get(obj, "ODB"), "DBPATH") or ""
    return data_path(FilePaths.native(directory) / get(obj, "FILENAME"), ".DBF")


def table_structure(obj):
    fields = [
        [get(column, "NAME"), "M", 10, 0] if get(column, "TYPE") == "V" else
        [get(column, "NAME"), get(column, "TYPE"), get(column, "WIDTH"), get(column, "DECS")]
        for column in get(obj, "APCOLUMNS")
    ]
    fields.append(["___ODB", "C", 5, 0])
    return fields


def table_open(vm, obj, *_, create=True, repair_indexes=True):
    from .objectdb_index import attach_column_orders

    owner = get(obj, "ODB")
    if not get(owner, "CONNECTED"):
        return False
    if table_area(vm, obj) is not None:
        return True
    columns = get(obj, "APCOLUMNS")
    if any(get(column, "TYPE") == "V" for column in columns) and table_primary(vm, obj) is None:
        return False
    path = table_file(obj).resolve()
    read_only = get(obj, "READONLY")
    creating = not path.is_file()
    if creating and (read_only or not create):
        return False
    saved_area = vm.work_areas.selected
    try:
        with owner.concurrency.view(exclusive=creating):
            if not path.is_file():
                if read_only or not create:
                    return False
                vm.work_areas.create(str(path), table_structure(obj), "DBFNTX")
            vm.work_areas.use(True, "DBFNTX", str(path), get(obj, "ALIAS"), get(owner, "MULTIUSER"), read_only)
            area = vm.work_areas.current
            area.read_guard = owner.concurrency.view
            repair = False
            try:
                repair = repair_indexes and not read_only and area.lock_table()
                attach_column_orders(area, get(obj, "AINDICES"), repair=repair)
            except Exception:
                vm.work_areas.close_area()
                raise
            finally:
                if repair:
                    area.unlock()
            update(obj, AREA=vm.work_areas.selected, ENGAGED=True)
    except TableLockedError:
        db_error(vm, 953, "The database is not available", get(obj, "ALIAS"))
        return False
    finally:
        vm.work_areas.selected = saved_area
    return True


def table_close(vm, obj, *_):
    area = table_area(vm, obj)
    if area is not None:
        owner = get(obj, "ODB")
        if get(owner, "INPROCESS") and area in get(owner, "TXCHANGES"):
            return db_error(vm, 912, "Cannot close a table with a pending transaction")
        previous = vm.work_areas.selected
        try:
            vm.work_areas.selected = get(obj, "AREA")
            vm.work_areas.close_area()
        finally:
            vm.work_areas.selected = previous
    update(obj, AREA=None, ENGAGED=False)
    return obj


def table_record_count(vm, obj, *_):
    if not table_open(vm, obj):
        return 0
    area = table_area(vm, obj)
    with area.consistent_view():
        return area.lastrec()


def index_init(vm, obj, table=None, alias=None, columns=None, directions=None, case_sensitive=None,
               primary=None, unique=None, expression=None, temporary=None, condition=None, *_):
    table, alias, columns, directions = map(argument, (table, alias, columns, directions))
    columns = [name.upper() for name in columns] if isinstance(columns, list) else []
    indices = get(table, "AINDICES")
    coordinates = [table_column(vm, table, column, result="position") for column in columns]
    primary = argument(primary, False)
    alias = alias or ("PRIMARY" if primary else "")
    if primary and get(table, "NPRIKEY") is not None:
        return db_error(vm, 914, "Table already has primary key")
    update(obj, OTABLE=table, ALIAS=alias.upper(), ACOLUMNS=columns, ACOLPOS=coordinates,
           AORDER=directions if directions is not None else [False] * len(columns),
           LCASESENS=argument(case_sensitive, False), LUNIQUE=primary or argument(unique, False),
           CEXPR=argument(expression), ISEXPR=bool(argument(expression)),
           ISTEMP=argument(temporary, False), CFOR=argument(condition), NORD=len(indices) + 2)
    if primary:
        update(table, NPRIKEY=len(indices) + 2)
    indices.append(obj)
    return obj


def table_primary(vm, obj, *_):
    position = get(obj, "NPRIKEY")
    return get(obj, "AINDICES")[position - 2] if position else None


def column_init(vm, obj, table=None, name=None, kind=None, width=None, decimals=None,
                description=None, not_null=None, picture=None, domain=None, autoinc=None,
                inc_by=None, encode=None, decode=None, *_):
    table, name, kind = map(argument, (table, name, kind))
    if not isinstance(name, str) or not isinstance(kind, str):
        return vm.signal_error("UPPER", 1102, [name if not isinstance(name, str) else kind])
    name, kind = name.upper(), kind.upper()
    kind = {"CHAR": "C", "NUM": "N", "LOG": "L", "DATE": "D", "VLF": "V"}.get(kind, kind)
    lengths = {"C": 1, "N": 10, "D": 8, "L": 1, "M": 10, "V": 0}
    if kind not in lengths:
        return db_error(vm, 932, "Invalid column type")
    columns = get(table, "ACOLUMNS")
    if any(get(col, "NAME") == name for col in columns):
        return db_error(vm, 940, "Column name already exists")
    width = 0 if kind == "V" else argument(width, lengths[kind])
    decimals = 0 if kind == "V" else argument(decimals, 0)
    update(obj, OTABLE=table, NAME=name, TYPE=kind, WIDTH=width,
           DECS=decimals, DESC=argument(description, ""), NOTNULL=argument(not_null, False),
           PICTURE=argument(picture), DOMAIN=argument(domain), AUTOINC=argument(autoinc, False),
           INCBY=argument(inc_by), CENCODE=argument(encode), CDECODE=argument(decode),
           NPOS=len(columns) + 1)
    columns.append(obj)
    get(table, "APCOLUMNS").append(obj)
    return obj


def column_mapped(vm, obj, *_):
    return get(obj, "CENCODE") is not None or get(obj, "CDECODE") is not None


def double_to_binary(vm, value=None, *_):
    value = argument(value)
    number = float(value) if type(value) in NUMERIC_TYPES else 0
    return struct.pack("<d", number).decode("cp437")


def binary_to_double(vm, value=None, *_):
    value = argument(value)
    number = struct.unpack("<d", value[:8].encode("cp437"))[0] if isinstance(value, str) and len(value) >= 8 else 0
    return FormattedNumber(str(number) if isfinite(number) else "0", vm.decimal_places)


DB_FIELDS = ("NAME", "DBPATH", "LOGPATH", "ALWAYSCOMMIT", "LIMPLICIT", "NTIMEOUT", "MULTIUSER", "RECYCLE",
             "AUTOALTER", "TESTSTRUCT", "BONUPDATE", "INDEXCLASS", "INPROCESS", "SYSROLLBACK", "ATABLES",
             "CONNECTED", "ASAVEPOINTS", "TXCHANGES")
TABLE_FIELDS = ("ODB", "FILENAME", "ALIAS", "DESC", "TRANSACT", "SINGLETON", "READONLY", "TABPATH",
                "ACOLUMNS", "APCOLUMNS", "AINDICES", "AREA", "ENGAGED", "CARGO", "NPRIKEY")
COLUMN_FIELDS = ("OTABLE", "NAME", "TYPE", "WIDTH", "DECS", "DESC", "NOTNULL", "PICTURE", "DOMAIN",
                 "AUTOINC", "INCBY", "CENCODE", "CDECODE", "NPOS", "CARGO")

INDEX_FIELDS = ("OTABLE", "ALIAS", "ACOLUMNS", "ACOLPOS", "AORDER", "LCASESENS", "LUNIQUE",
                "CEXPR", "ISEXPR", "ISTEMP", "CFOR", "BFOR", "NORD")

def context_factory(vm, *_):
    from .objectdb_context import FIELDS, METHODS

    return factory(vm, name="context", fields=FIELDS, entries=METHODS)


def rule_factory(vm, *_):
    from .objectdb_rules import rule_init

    return factory(vm, name="rule", entries={"INIT": rule_init})


def db_recover_log(vm, obj, path=None, *_):
    from .objectdb_log_restore import recover_log

    return recover_log(vm, obj, argument(path))


OBJECTDB_FUNCTIONS = {
    "ODADDUSER": add_user, "D2BIN": double_to_binary, "BIN2D": binary_to_double,
    "DB": partial(factory, name="db", class_fields=DB_FIELDS, class_entries={
        "DEFINE": db_define, "VERSION": lambda vm, obj, *_: "1.2j", "TOPTAB": db_top_table,
        "TABLE": db_table, "OPEN": db_open, "TX": db_transaction_active,
        "LOGON": db_logon, "LOGOFF": db_logoff, "CLOSE": db_close, "BEGIN": db_begin,
        "COMMIT": db_commit, "SAVE": db_save, "ROLLBACK": db_rollback, "RECOVERLOG": db_recover_log,
    }),
    "TABLE": partial(factory, name="table", fields=TABLE_FIELDS, entries={
        "INIT": table_init, "NUMCOLS": partial(table_count, field="ACOLUMNS"),
        "NUMPHYSCOLS": partial(table_count, field="APCOLUMNS"),
        "GETCOLUMN": partial(table_column, result="column"), "COLPOS": partial(table_column, result="position"),
        "PHYSCOLPOS": partial(table_column, result="position"), "PATH": table_path,
        "STATUS": partial(db_state, field="ENGAGED", default=False), "OPEN": table_open, "CLOSE": table_close,
        "NUMRECS": table_record_count, "PRIMARYKEY": table_primary,
    }),
    "CONTEXT": context_factory, "RULE": rule_factory,
    "COLUMN": partial(factory, name="column", fields=COLUMN_FIELDS,
                      entries={"INIT": column_init, "ISMAPPED": column_mapped}),
    **{name.upper(): partial(factory, name=name, fields=INDEX_FIELDS,
                           entries={"INIT": index_init, "EXPRESSION": partial(db_state, field="CEXPR")})
       for name in ("ntxIndex", "cmxIndex", "sixIndex")},
}
