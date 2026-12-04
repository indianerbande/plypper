"""Database, resource-file and array-browser services of the OOP library."""

from .dbf import Table
from .locking import TableLockedError, TableLocks
from .numeric import NUMERIC_TYPES
from .oop_classes import new_instance
from .storage import data_path, recover_table
from .superclass import SuperObject
from .terminal import KEY_CODES, color_attribute


def arguments(args, defaults):
    from .runtime import Cell

    values = []
    for index, default in enumerate(defaults):
        argument = args[index] if index < len(args) else None
        if isinstance(argument, Cell):
            if argument.value is None:
                argument.value = default
            argument = argument.value
        values.append(default if argument is None else argument)
    return values


def array_max(vm, array=None, *_):
    if not isinstance(array, list):
        return 0
    return max((len(item) for item in array if vm.valtype(item) == "C"), default=0)


def array_trim(vm, array=None, width=None, *_):
    if isinstance(array, list) and type(width) in NUMERIC_TYPES:
        width = max(0, int(width))
        for index, item in enumerate(array):
            if vm.valtype(item) == "C":
                array[index] = item[:width].ljust(width)
    return array


def color_type(vm, marked=None, identifier=None, *_):
    if type(marked) is not bool:
        return vm.signal_error("conditional", 1066, [marked], substitute=False)
    if not marked:
        return [1, 2]
    for marker, color in (("L", 7), ("D", 5)):
        if vm.apply_binary("CONTAINS", marker, identifier):
            return [color, color + 1]
    return [3, 4]


def skip_function(vm, *args):
    from .runtime import Cell

    requested, position, array = arguments(args, [None, None, None])
    if vm.apply_binary("EQUAL", requested, 0):
        moved = 0
    elif vm.apply_binary("GREATER", requested, 0):
        moved = min(requested, vm.apply_binary("SUBTRACT", vm.len(array), position))
    else:
        moved = max(requested, vm.apply_binary("SUBTRACT", 1, position))
    result = vm.apply_binary("ADD", position, moved)
    if len(args) > 1 and isinstance(args[1], Cell):
        args[1].value = result
    return moved


NAVIGATION = {KEY_CODES[key]: message for key, message in (
    ("down", "DOWN"), ("up", "UP"), ("left", "LEFT"), ("right", "RIGHT"),
    ("tab", "RIGHT"), ("backtab", "LEFT"), ("home", "HOME"), ("end", "END"),
    ("pagedown", "PAGEDOWN"), ("pageup", "PAGEUP"), ("ctrl-pageup", "GOTOP"),
    ("ctrl-pagedown", "GOBOTTOM"), ("ctrl-left", "PANLEFT"), ("ctrl-right", "PANRIGHT"),
    ("ctrl-home", "PANHOME"), ("ctrl-end", "PANEND"))}


def tb_control(vm, *args):
    if len(args) != 2 or type(args[1]) not in NUMERIC_TYPES or args[1] not in NAVIGATION:
        return False
    vm.get_member(args[0], NAVIGATION[args[1]], [])
    return True


def tb_array(vm, *_):
    return new_instance(vm, "TBARRAY", "TOP LEFT BOTTOM RIGHT ARRAY MARKED LASTKEYPRESSED ACTIVE WIDTH COLORSPEC",
                        {"TBARRAYNEW": array_new, "SHOW": array_show})


def array_new(vm, obj, *args):
    array, top, left, bottom, right = arguments(args, [None] * 5)
    if not isinstance(array, list):
        return obj
    top = 0 if top is None else top
    left = 0 if left is None else left
    bottom = min(vm.terminal.row_count - 1, len(array)) - 1 if bottom is None else bottom
    right = left + array_max(vm, array) - 1 if right is None else right
    obj.values.update(TOP=top, LEFT=left, BOTTOM=bottom, RIGHT=right, ARRAY=vm.invoke("ACLONE", [array]),
                      MARKED=[False] * len(array), ACTIVE=1, LASTKEYPRESSED=0, WIDTH=right-left+1,
                      COLORSPEC="BG+/B , N  /BG,RG+/B , RG+/BG,R+ /B , R  /BG,RB+/B , RB /BG")
    return obj


def array_show(vm, obj, *args):
    f = obj.values
    _, display = arguments(args, [f["ACTIVE"], False])
    screen = vm.terminal
    top, left, bottom, _ = [vm.apply_binary("SUBTRACT", f[name], 1)
                            for name in ("TOP", "LEFT", "BOTTOM", "RIGHT")]
    top, left = max(0, int(top)), max(0, int(left))
    height = max(1, min(screen.row_count - 1, int(bottom)) - top + 1)
    width = max(1, min(screen.column_count - left, f["WIDTH"]))
    values, marked = f["ARRAY"], f["MARKED"]
    colors = [color_attribute(color) for color in f["COLORSPEC"].split(",")]
    if not values:
        # The original TBrowse exits the application before returning a row.
        vm.quit()
    selected = f["ACTIVE"] - 1
    first = max(0, min(selected, len(values) - height))
    f["LASTKEYPRESSED"] = 0
    while True:
        for row in range(height):
            index = first + row
            text, color = "", colors[0]
            if index < len(values):
                value = vm.array_get(values, index + 1)
                if isinstance(value, str):
                    text = value
                elif type(value) in NUMERIC_TYPES:
                    text = vm.str(value).rjust(width)
                elif isinstance(value, bool):
                    text = ("T" if value else "F").center(width)
                elif vm.valtype(value) == "D":
                    text = vm.dates.render(value)
                pair = color_type(vm, vm.array_get(marked, index + 1), text[-6:].strip(" "))
                color = colors[pair[int(index == selected)] - 1]
            screen.write(top + row, left, text[:width].ljust(width), color)
        screen.cursor(top + max(0, selected - first), left)
        if display:
            return obj
        f["ACTIVE"] = selected + 1
        key = vm.inkey(0)
        page = max(1, height - 1)
        movement = {24: 1, 5: -1, 3: page, 18: -page, 1: -len(values), 6: len(values)}
        if key not in movement:
            f["LASTKEYPRESSED"] = key
            return obj
        selected = max(0, min(len(values) - 1, selected + movement[key]))
        if key in (3, 18):
            first = max(0, min(len(values) - height, first + movement[key]))
        first = min(max(first, selected - height + 1), selected)


def database(vm, *_):
    return new_instance(vm, "DATABASE", "DBFILE ALIAS READONLY EXLUSIVE OPENTIMEOUT INDEXFILE INDEXKEY INDEXORDER",
                        {"NEWDATABASE": database_new, "OPEN": database_open, "OPENINDEX": database_indexes,
                         "ACTIVATE": database_activate, "CLOSE": database_close, "REINDEX": database_reindex,
                         "SETORDER": lambda vm, obj, *args: obj},
                        readonly="SELECTAREA AREABEFORE ISOPEN FILEISLOCKED RECORDISLOCKED STATUS")


def database_new(vm, obj, *args):
    from .runtime import Cell

    name, exclusive, readonly, alias = arguments(args, ["?", False, False, None])
    exists = vm.invoke("FILE", [name])
    obj.values.update(DBFILE=name, ALIAS=alias, READONLY=readonly, EXLUSIVE=exclusive, OPENTIMEOUT=5,
                      INDEXFILE=[], INDEXKEY=[], INDEXORDER=0, SELECTAREA=0, AREABEFORE=0, ISOPEN=False,
                      FILEISLOCKED=False, RECORDISLOCKED=False, STATUS="OK" if exists else "File not found")
    if not exists and args and isinstance(args[0], Cell):
        args[0].value = "?"
    return obj


def database_open(vm, obj, *_):
    f, work = obj.values, vm.work_areas
    previous = work.selected
    remaining = f["OPENTIMEOUT"]
    while remaining > 0:
        try:
            if vm.db_use(True, "DBFNTX", f["DBFILE"], f["ALIAS"], not f["EXLUSIVE"], f["READONLY"]):
                break
        except TableLockedError:
            pass
        remaining -= 1
        vm.terminal.pause(1000)
        if remaining <= 0:
            f.update(FILEISLOCKED=True, RECORDISLOCKED=True, STATUS="Access denied")
            work.select_area(previous)
            return obj
    f.update(SELECTAREA=work.selected, ISOPEN=True, STATUS="OK")
    work.select_area(previous)
    return obj


def database_activate(vm, obj, *_):
    obj.values["AREABEFORE"] = vm.work_areas.selected
    vm.db_select_area(obj.values["SELECTAREA"])
    return obj


def database_indexes(vm, obj, *args):
    files, keys = arguments(args, [None, None])
    previous = vm.work_areas.selected
    vm.db_select_area(obj.values["SELECTAREA"])
    if vm.work_areas.current.table is None:
        database_open(vm, obj)
        database_activate(vm, obj)
    # The original validates the two lists and restores the area only when
    # at least one pair was supplied. It never opens an index file here.
    string_pair = isinstance(files, str) and isinstance(keys, str)
    array_pair = isinstance(files, list) and isinstance(keys, list) and files and keys
    if string_pair or array_pair:
        vm.work_areas.select_area(previous)
    return obj


def database_reindex(vm, obj, *_):
    previous = vm.work_areas.selected
    vm.db_select_area(obj.values["SELECTAREA"])
    vm.invoke("DBREINDEX", [])
    obj.values["INDEXORDER"] = 1
    vm.work_areas.select_area(previous)
    return obj


def database_close(vm, obj, *_):
    work = vm.work_areas
    previous = work.selected
    vm.db_select_area(obj.values["SELECTAREA"])
    work.close_area()
    work.select_area(previous)
    return obj


def record(vm, *_):
    return new_instance(vm, "RECORD", "CONTENT", {"NEWRECORD": record_new, "GETRECORD": record_get,
                                                  "SAVERECORD": record_save}, readonly="FIELDNAME ORIGIN")


def record_new(vm, obj, *_):
    obj.values.update(CONTENT=[], FIELDNAME=[], ORIGIN=[])
    return obj


def record_get(vm, obj, *args):
    number, = arguments(args, [None])
    f, db = obj.values, vm.work_areas.current
    if f["CONTENT"] is None:
        f["CONTENT"] = record_new(vm, obj)
    if number is not None:
        vm.invoke("DBGOTO", [number])
    if db.table is not None:
        for index, field in enumerate(db.table.fields, 1):
            f["FIELDNAME"].append(field.name)
            content = f["CONTENT"]
            value = vm.get_db_field(index)
            if isinstance(content, SuperObject):
                # DEFAULT can store the constructor result in CONTENT. Clipper
                # then appends to the object's array after its declared slots.
                content.values[len(content.values) + 1] = value
            elif isinstance(content, list):
                content.append(value)
            else:
                return vm.signal_error("AADD", 1123, [content, value])
        f["ORIGIN"] = vm.invoke("ACLONE", [f["CONTENT"]]) if isinstance(f["CONTENT"], list) else None
    return obj


def record_save(vm, obj, *args):
    number, = arguments(args, [None])
    f, db = obj.values, vm.work_areas.current
    if db.table is not None:
        if number is None:
            vm.invoke("DBAPPEND", [])
        else:
            db.go_to(number)
        if not db.eof() and not db.bof():
            for i, name in enumerate(f["FIELDNAME"], 1):
                vm.put_db_field(db.field_pos(name), vm.array_get(f["CONTENT"], i))
    return obj


def resource(vm, *_):
    return new_instance(vm, "RESOURCE", "NAME ID TYPE DATA", {"NEW": resource_new})


def resource_new(vm, obj, *args):
    obj.values.update(zip(("NAME", "ID", "TYPE", "DATA"), arguments(args, [None] * 4)))
    return obj


def resource_file(vm, *_):
    return new_instance(vm, "RESOURCEFI", "FILENAME",
                        {"INIT": store_init, "OPEN": store_open, "CLOSE": store_close,
                         "ADD": store_add, "CREATE": store_create}, readonly="AREA OLDAREA", protected="RSCARRAY")


def store_init(vm, obj, *args):
    name, = arguments(args, [None])
    if name is None:
        name, = arguments(args, [vm.invoke("DELEXTENSION", [vm.invoke("NAMEOF", ["DBR"])])])
    base = vm.invoke("DELEXTENSION", [name])
    if not vm.invoke("FILEVALID", [base]):
        base = vm.invoke("DELEXTENSION", [vm.invoke("NAMEOF", ["DBR"])])
    obj.values.update(FILENAME=base, RSCARRAY=[], AREA=0)
    return obj


def store_add(vm, obj, *args):
    item, = arguments(args, [None])
    if vm.valtype(item) == "O":
        items = obj.values["RSCARRAY"]
        if not isinstance(items, list):
            return vm.signal_error("AADD", 1123, [items, item])
        items.append(item)


def store_open(vm, obj, *args):
    create, = arguments(args, [False])
    name = obj.values["FILENAME"] + ".DBR"
    if not vm.invoke("FILE", [name]):
        if not create:
            return False
        store_create(vm, obj)
    obj.values["OLDAREA"] = vm.work_areas.selected
    vm.db_use(True, None, name)
    obj.values["AREA"] = vm.work_areas.selected
    return True


def store_close(vm, obj, *_):
    vm.db_select_area(obj.values["AREA"])
    vm.work_areas.close_area()
    vm.db_select_area(obj.values["OLDAREA"])
    return obj


def store_create(vm, obj, *_):
    name = obj.values["FILENAME"]
    if name is None:
        name = obj.values["FILENAME"] = vm.invoke("DELEXTENSION", [vm.invoke("NAMEOF", ["DBR"])])
    path = vm.work_areas.paths.location(name + ".DBR", "")
    lease = TableLocks(path, shared=False)
    try:
        recover_table(path)
        fields = [["TYPE", "C", 5, 0], ["ID", "C", 6, 0], ["NAME", "C", 32, 0], ["DATA", "M", 10, 0]]
        new = Table.create(path, fields, cdx=vm.work_areas.default_driver == "DBFCDX")
        old_memo = data_path(path.with_suffix(".DBT"), "").exists()
        backups = [(data_path(path.with_suffix(".~BR"), ""), path.read_bytes())] if path.exists() else []
        new.write(backups)
        # DOS renames the bare stem here, even though its existence check
        # refers to the .DBT. A normal resource file thus has only a .~BR backup.
        if old_memo:
            memo_backup = data_path(path.with_suffix(".~BT"), "")
            memo_backup.unlink(missing_ok=True)
            bare = data_path(path.with_suffix(""), "")
            if bare.is_file():
                bare.rename(memo_backup)
    finally:
        lease.close()
    return obj


def has_field(vm, name=None, *_):
    table = vm.work_areas.current.table
    return table is not None and any(field.name == name for field in table.fields)


def add_fields(vm, *args):
    areas = vm.work_areas
    db = areas.current
    if db.table is None:
        return False
    fields, _ = arguments(args, [None, True])
    db.writable_table()
    if not db.lock_table():
        raise TableLockedError("The schema update needs a file lock")
    try:
        with db.consistent_view():
            migrate_fields(vm, db, fields)
    finally:
        db.unlock()
    vm.invoke("WAITFORKEY", ["Update ist abgschlossen"])
    return True


def migrate_fields(vm, db, fields):
    old = db.area()
    db.flush()
    progress = vm.invoke("PROGRESS", [])
    title = "Update Datenbank"
    vm.get_member(progress, "NEWPROGRESS", [2, title, "Vorbereiten der Datenbank " + db.alias])
    vm.get_member(progress, "SHOW", [])
    try:
        vm.get_member(progress, "UPDATE", [1])
        schema = [*db.structure(), *fields]
        vm.get_member(progress, "UPDATE", [2])
        backup = data_path(old.path.with_suffix(".~BF"), "")
        memo_backup = data_path(old.path.with_suffix(".~BT"), "")
        # DOS rename refuses to overwrite an existing backup. Its next
        # staged schema then remains in the temporary table beside the source.
        staged = backup.exists() or (old.memo is not None and memo_backup.exists())
        path = old.path.with_name("_-_-_-_-.DBF") if staged else old.path
        new = Table.create(path, schema, cdx=db.driver == "DBFCDX", memo_block=db.memo_block)
    finally:
        vm.get_member(progress, "HIDE", [])

    vm.get_member(progress, "NEWPROGRESS", [len(old.records), title, "Vorhandene Daten übertragen ... "])
    vm.get_member(progress, "SHOW", [])
    try:
        mappings = new.transfer_fields(old)
        for index, record in enumerate(old.records, 1):
            vm.get_member(progress, "UPDATE", [index])
            copy = new.transfer_record(old, record, mappings)
            copy[0] = 32
            new.records.append(copy)
    finally:
        vm.get_member(progress, "HIDE", [])

    if staged:
        lease = TableLocks(path, shared=False)
        try:
            new.write()
        finally:
            lease.close()
    else:
        backups = [(backup, old.path.read_bytes())]
        if old.memo is not None:
            backups.append((memo_backup, old.memo.path.read_bytes()))
        indexes = [index.rebuild(new) for index in db.indexes]
        new.write([*backups, *db.index_writes(indexes)])
        db.table, db.indexes = new, indexes
        db.file_version = db.disk_version(path)
    db.clear_index()
    db.set_filter()
    db.go_top()


OOP_DATA_FUNCTIONS = {
    "DATABASE": database, "RECORD": record, "TBARRAY": tb_array, "COLORTYPE": color_type,
    "SKIPFUNCTION": skip_function, "SKIPFUNCTI": skip_function, "AMAX": array_max, "ATRIM": array_trim,
    "TBCONTROL": tb_control, "ADDFIELDS": add_fields, "CHANGEFIELDS": lambda vm, *args: None,
    "HASFIELD": has_field, "COMPSTRUCT": lambda vm, *args: [], "RESOURCE": resource,
    "RESOURCEFILE": resource_file, "RESOURCEFI": resource_file,
}
OOP_DATA_FUNCTIONS["CHANGEFIEL"] = OOP_DATA_FUNCTIONS["CHANGEFIELDS"]
