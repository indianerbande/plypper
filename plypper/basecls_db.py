"""Database and field objects from the BASECLS archive."""

from contextlib import contextmanager
from functools import partial

from .numeric import NUMERIC_TYPES
from .oop_system import argument
from .rcoop_data import write_field


@contextmanager
def work_area(vm, number):
    previous = vm.work_areas.selected
    vm.db_select_area(number)
    try:
        yield vm.work_areas.current
    finally:
        vm.work_areas.selected = previous


def new_object(vm, name):
    from .basecls import create

    return create(vm, name=name)


def table_open(vm, obj, new_area=None, *_):
    slots = obj.values
    if not vm.db_use(True, None, slots["CDBFNAME"], None, not slots["LEXCLUSIVE"], slots["LREADONLY"]):
        return obj
    slots.update(NWORKAREA=vm.work_areas.selected, LOPEN=True, LFILELOCKED=False, LRECLOCKED=False)
    if isinstance(slots["AINDEX"], list):
        for index in slots["AINDEX"]:
            vm.get_member(index, "OPEN", [])
    else:
        vm.signal_error("AEVAL", 2017, [slots["AINDEX"]])

    return obj


def table_init(vm, obj, name=None, area=None, exclusive=None, readonly=None, *_):
    slots = obj.values
    name = argument(name)
    area = argument(area, 0)
    slots.update(CDBFNAME=name, LREADONLY=False, LEXCLUSIVE=argument(exclusive, True), LOPEN=False)
    if type(area) not in NUMERIC_TYPES:
        vm.signal_error(">=", 1076, [area, 0])
        return obj
    table_open(vm, obj)
    if slots["LOPEN"]:
        with work_area(vm, slots["NWORKAREA"]) as table:
            fields = [
                field_init(vm, new_object(vm, "FLD"), obj, i, column.name, column.kind,
                           column.length, column.decimals)
                for i, column in enumerate(table.area().fields, 1)
            ]
        slots.update(ARELATIONS=[], AFIELDS=fields, AINDEX=[], NORDER=None, AUTOPOS=True, NFIELDS=len(fields))
    return obj


def table_close(vm, obj, *_):
    slots = obj.values
    if slots["LOPEN"]:
        with work_area(vm, slots["NWORKAREA"]):
            vm.work_areas.close_area()
            vm.signal_error("ORDLISTCLE", 2001, subsystem="DBCMD", substitute=False)
    return obj


def field_init(vm, obj, table=None, position=None, name=None, kind=None, length=None, decimals=None, *_):
    table = argument(table)
    position, name, kind, length, decimals = map(argument, (position, name, kind, length, decimals))
    obj.values.update(OTABLE=table, NWORKAREA=vm.get_member(table, "NWORKAREA"), NPOS=position,
                      CNAME=name, CTYPE=kind, NLEN=length, NDEC=decimals)
    return obj


def field_descriptor(vm, obj, *_, field):
    return obj.values[field]


def field_table_name(vm, obj, *_):
    return vm.get_member(obj.values["OTABLE"], "CNAME")


def field_value(vm, obj, value=None, *_, write=False):
    slots = obj.values
    if slots["NWORKAREA"] is None:
        return vm.signal_error("FIELDPUT" if write else "FIELDGET", 1004,
                               description="No exported method", gencode=13)
    with work_area(vm, slots["NWORKAREA"]):
        if write:
            value = argument(value)
            write_field(vm, slots["NPOS"], value)
            return value
        return vm.get_db_field(slots["NPOS"])


def macro_block(expression, parameters=()):
    from .compiler import compile_macro
    from .runtime import Block

    if isinstance(expression, str):
        return Block(list(parameters), compile_macro(expression, parameters), {})


def virtual_init(vm, obj, table=None, name=None, expression=None, kind=None, length=None, decimals=None, *_):
    field_init(vm, obj, table, 0, name, kind, length, decimals)
    expression = argument(expression)
    obj.values.update(CEXP=expression, BEXP=macro_block(expression))
    return obj


def virtual_read(vm, obj, *_):
    slots = obj.values
    with work_area(vm, slots["NWORKAREA"]):
        return vm.eval(slots["BEXP"])


def virtual_write(vm, obj, value=None, *_):
    return argument(value)


def table_field(vm, obj, index=None, value=None, *_, message=None):
    item = vm.array_get(obj.values["AFIELDS"], argument(index))
    if message == "_VALUE":
        return vm.get_member(item, message, [argument(value)])
    if message is not None:
        return vm.get_member(item, message)
    return item


def table_field_position(vm, obj, name=None, *_):
    name = argument(name)
    if not isinstance(name, str):
        return vm.signal_error("UPPER", 1102, [name])
    key = name.upper()
    return next((i for i, field in enumerate(obj.values["AFIELDS"], 1) if field.values["CNAME"] == key), 0)


def table_add_virtual(vm, obj, name=None, expression=None, *_):
    field = virtual_init(vm, new_object(vm, "FLDVIRT"), obj, name, expression)
    obj.values["AFIELDS"].append(field)
    return obj


def table_operation(vm, obj, *args, operation, fallback=None):
    if obj.values["NWORKAREA"] is None:
        return fallback
    with work_area(vm, obj.values["NWORKAREA"]) as area:
        return getattr(area, operation)(*(argument(value) for value in args))


def table_move(vm, obj, value=None, *_, operation):
    args = [argument(value, 1)] if operation in ("skip", "go_to") else []
    table_operation(vm, obj, *args, operation=operation)
    if operation not in ("delete", "recall"):
        return obj


def table_append(vm, obj, *_):
    table_operation(vm, obj, operation="append")


def table_lock(vm, obj, count=None, *_, whole_table=False):
    operation = "lock_table" if whole_table else "lock_record"
    locked = table_operation(vm, obj, operation=operation, fallback=False)
    obj.values["LFILELOCKED" if whole_table else "LRECLOCKED"] = locked
    return locked if whole_table else vm.get_member(obj, "LLOCKED")


def table_unlock(vm, obj, *_):
    table_operation(vm, obj, operation="unlock")
    obj.values.update(LFILELOCKED=False, LRECLOCKED=False)
    return obj


def table_seek(vm, obj, key=None, soft=None, last=None, *_):
    with work_area(vm, obj.values["NWORKAREA"]):
        vm.work_areas.seek(argument(key), argument(soft), argument(last, False))
    if obj.values["AUTOPOS"] is True:
        table_relation_position(vm, obj)
    return obj


def dictionary_field_init(vm, obj, table=None, position=None, name=None, kind=None, length=None,
                          decimals=None, update=None, *_):
    field_init(vm, obj, table, position, name, kind, length, decimals)
    update = argument(update)
    if not isinstance(update, str):
        return vm.signal_error("+", 1081, ["{|value|", update])
    obj.values.update(CUPDATE=update, BUPDATE=macro_block(update, ("VALUE",)))
    return obj


def dictionary_field_write(vm, obj, value=None, *_):
    slots = obj.values
    with work_area(vm, slots["NWORKAREA"]):
        accepted = vm.eval(slots["BUPDATE"], argument(value))
        if type(accepted) is not bool:
            return vm.signal_error("conditional", 1066, [accepted], substitute=False)
        if accepted:
            write_field(vm, slots["NPOS"], argument(value))


def index_init(vm, obj, table=None, name=None, expression=None, block=None, unique=None, *_):
    table, name, expression, block, unique = map(argument, (table, name, expression, block, unique))
    obj.values.update(OTABLE=table, CNAME=name, CKEYEXP=expression, BKEYEXP=block, LUNIQUE=unique,
                      NORDER=1, LOPEN=False)
    return obj


def index_build(vm, obj, *_):
    slots = obj.values
    if vm.valtype(slots["BKEYEXP"]) != "B":
        return vm.eval(slots["BKEYEXP"])
    with work_area(vm, vm.get_member(slots["OTABLE"], "NWORKAREA")) as area:
        area.create_index(slots["CNAME"], slots["CKEYEXP"], slots["BKEYEXP"], slots["LUNIQUE"])
    return obj


def index_open(vm, obj, *_):
    slots = obj.values
    with work_area(vm, vm.get_member(slots["OTABLE"], "NWORKAREA")) as area:
        vm.db_set_index(slots["CNAME"])
        path = vm.work_areas.paths.location(slots["CNAME"], ".NTX", search=True)
        for i, index in enumerate(area.indexes, 1):
            if index.path == path:
                slots.update(NORDER=i, LOPEN=True)
                break
    return obj


def index_close(vm, obj, *_):
    slots = obj.values
    with work_area(vm, vm.get_member(slots["OTABLE"], "NWORKAREA")) as area:
        area.clear_index()
        slots["LOPEN"] = False
    return obj


def index_seek(vm, obj, key=None, soft=None, *_):
    slots = obj.values
    table = slots["OTABLE"]
    with work_area(vm, vm.get_member(table, "NWORKAREA")) as area:
        area.set_order(slots["NORDER"] if slots["LOPEN"] else 0)
        return vm.work_areas.seek(argument(key), argument(soft))


def index_rebuild(vm, obj, *_):
    with work_area(vm, vm.get_member(obj.values["OTABLE"], "NWORKAREA")) as area:
        area.reindex()
    return obj


def scope_set(vm, obj, index=None, low=None, high=None, *_):
    obj.values.update(OINDEX=argument(index), SCOPELO=argument(low), SCOPEHIGH=argument(high),
                      SCOPEON=True, HITEOF=False, HITBOF=False)
    return obj


def scope_clear(vm, obj, *_):
    obj.values.update(OINDEX=None, SCOPELO=None, SCOPEHIGH=None, SCOPEON=False, HITEOF=False, HITBOF=False)
    return obj


def scope_contains(vm, obj, *_):
    slots = obj.values
    with work_area(vm, slots["NWORKAREA"]):
        block = vm.get_member(slots["OINDEX"], "BKEYEXP")
        if block is None:
            return False
        key = vm.eval(block)
    if slots["SCOPELO"] is not None and not vm.apply_binary("GREATER", key, slots["SCOPELO"]):
        return False
    return slots["SCOPEHIGH"] is None or vm.apply_binary("LESS", key, slots["SCOPEHIGH"])


def scope_move(vm, obj, *_, operation):
    slots = obj.values
    with work_area(vm, slots["NWORKAREA"]) as area:
        if slots["SCOPEON"]:
            index = slots["OINDEX"]
            area.set_order(vm.get_member(index, "NORDER"))
        getattr(area, operation)()
    slots.update(HITEOF=False, HITBOF=False)
    return obj


def scope_skip(vm, obj, count=None, *_):
    count = int(argument(count, 1))
    slots = obj.values
    if not slots["SCOPEON"]:
        return table_move(vm, obj, count, operation="skip")
    direction = 1 if count > 0 else -1
    slots.update(HITEOF=False, HITBOF=False)
    with work_area(vm, slots["NWORKAREA"]) as area:
        for _ in range(abs(count)):
            previous = area.recno()
            area.skip(direction)
            if area.eof() or area.bof() or not scope_contains(vm, obj):
                area.go_to(previous)
                slots["HITEOF" if direction > 0 else "HITBOF"] = True
                break
    return obj


def table_reread(vm, obj, *_):
    table_operation(vm, obj, operation="refresh")
    return obj


def table_commit(vm, obj, *_, descendants=False):
    if descendants:
        for relation in obj.values["ARELATIONS"]:
            vm.get_member(relation.values["OCHILDTABLE"], "COMMIT", [])
    else:
        table_operation(vm, obj, operation="flush")
    return obj


def table_index_add(vm, obj, name=None, *_):
    indexes = obj.values["AINDEX"]
    name = argument(name)
    index = index_init(vm, new_object(vm, "INDEX"), obj, name)
    index.values["NORDER"] = len(indexes) + 1
    indexes.append(index)
    return obj


def table_index_create(vm, obj, name=None, expression=None, block=None, unique=None, *_):
    index = index_init(vm, new_object(vm, "INDEX"), obj, name, expression, block, unique)
    indexes = obj.values["AINDEX"]
    index.values["NORDER"] = len(indexes) + 1
    index_build(vm, index)
    indexes.append(index)
    return obj


def table_index_obj(vm, obj, index=None, *_):
    indexes = obj.values["AINDEX"]
    index = argument(index)
    if type(index) in NUMERIC_TYPES and 1 <= int(index) <= len(indexes):
        return indexes[int(index) - 1]
    if isinstance(index, str):
        return next((order for order in indexes if order.values["CNAME"] == index), None)


def table_index_order(vm, obj, order=None, *_):
    order = argument(order)
    with work_area(vm, obj.values["NWORKAREA"]) as area:
        area.set_order(order)
    obj.values["NORDER"] = order
    return obj


def table_indexes(vm, obj, *_, operation):
    for index in obj.values["AINDEX"]:
        vm.get_member(index, operation, [])
    return obj


def table_index_clear(vm, obj, *_):
    with work_area(vm, obj.values["NWORKAREA"]) as area:
        area.clear_index()
    obj.values["AINDEX"] = []
    return obj


def table_relation_add(vm, obj, key=None, child=None, index=None, *_):
    relation = relation_init(vm, new_object(vm, "ORELATION"), obj, key, child, index)
    obj.values["ARELATIONS"].append(relation)
    return obj


def table_relation_clear(vm, obj, *_):
    obj.values["ARELATIONS"] = []
    return obj


def table_relation_member(vm, obj, index=None, *_, member):
    relation = vm.array_get(obj.values["ARELATIONS"], argument(index))
    return vm.get_member(relation, member)


def table_relation_position(vm, obj, *_):
    for relation in obj.values["ARELATIONS"]:
        slots = relation.values
        key = vm.get_member(slots["OPARENTFIELD"], "VALUE")
        vm.get_member(slots["OCHILDINDEX"], "SEEK", [key])
    return obj


def relation_init(vm, obj, parent=None, field=None, child=None, index=None, *_):
    obj.values.update(zip(obj.values, map(argument, (parent, field, child, index))))
    return obj


def fields(*names):
    return dict.fromkeys(names, "E")


FIELD_SLOTS = fields("OTABLE", "NWORKAREA", "NPOS", "CNAME", "CTYPE", "NLEN", "NDEC")
FIELD_METHODS = {
    "INIT": field_init, "TABLENAME": field_table_name,
    "VALUE": field_value, "_VALUE": partial(field_value, write=True),
    **{method: partial(field_descriptor, field=field) for method, field in (
        ("FLDNAME", "CNAME"), ("FLDTYPE", "CTYPE"), ("FLDLEN", "NLEN"),
        ("FLDDEC", "NDEC"), ("FLDEXP", "CNAME"),
    )},
}
DBF_SLOTS = fields("NWORKAREA", "CDBFNAME", "ARELATIONS", "AFIELDS", "LREADONLY", "LEXCLUSIVE",
                   "NFIELDS", "AINDEX", "NORDER", "LOPEN", "LFILELOCKED", "LRECLOCKED", "AUTOPOS")
DBF_METHODS = {
    "INIT": table_init, "OPEN": table_open, "CLOSE": table_close, "ADDVIRTUAL": table_add_virtual,
    "FIELDPOS": table_field_position, "APPEND": table_append,
    "LOCKTABLE": partial(table_lock, whole_table=True), "LOCKRECORD": table_lock,
    "UNLOCK": table_unlock, "SEEK": table_seek, "REREAD": table_reread,
    "COMMIT": table_commit, "COMMITKIDS": partial(table_commit, descendants=True),
    "INDEXADD": table_index_add, "INDEXCREATE": table_index_create, "INDEXOBJ": table_index_obj,
    "INDEXORDER": table_index_order, "INDEXCLEAR": table_index_clear,
    **{method: partial(table_indexes, operation=operation) for method, operation in (
        ("INDEXBUILDALL", "BUILD"), ("INDEXOPEN", "OPEN"), ("INDEXCLOSE", "CLOSE"),
    )},
    "RELADD": table_relation_add, "RELCLEAR": table_relation_clear, "RELPOSITION": table_relation_position,
    "RELCOUNT": lambda vm, obj, *_: vm.len(obj.values["ARELATIONS"]),
    **{method: partial(table_relation_member, member=member) for method, member in (
        ("RELKEYFIELD", "OPARENTFIELD"), ("RELCHILDTABLE", "OCHILDTABLE"),
        ("RELCHILDINDEX", "OCHILDFIEL"),
    )},
    "NETERR": lambda vm, obj, *_: vm.network_error,
    **{method: partial(table_field, message=message) for method, message in (
        ("FIELDOBJ", None), ("FIELDGET", "VALUE"), ("FIELDPUT", "_VALUE"),
        ("FIELDNAME", "FLDNAME"), ("FIELDTYPE", "FLDTYPE"), ("FIELDLEN", "FLDLEN"), ("FIELDDEC", "FLDDEC"),
    )},
    **{method: partial(table_move, operation=operation) for method, operation in (
        ("SKIP", "skip"), ("GOTO", "go_to"), ("GOTOP", "go_top"), ("GOBOTTOM", "go_bottom"),
        ("DELETE", "delete"), ("RECALL", "recall"),
    )},
    **{method: partial(table_operation, operation=operation, fallback=fallback)
       for method, operation, fallback in (
           ("RECNO", "recno", 0), ("EOF", "eof", True), ("BOF", "bof", True),
           ("DELETED", "deleted", False), ("FOUND", "found_key", False),
       )},
}
SCOPE_SLOTS = fields("SCOPEHIGH", "SCOPELO", "SCOPEON", "OINDEX", "HITEOF", "HITBOF")
DB_CLASSES = {
    "DBFSCOPE": ({**DBF_SLOTS, **SCOPE_SLOTS}, {
        "SETSCOPE": scope_set, "SCOPECLEAR": scope_clear, "WITHINSCOPE": scope_contains,
        "SKIP": scope_skip, "GOTOP": partial(scope_move, operation="go_top"),
        "GOBOTTOM": partial(scope_move, operation="go_bottom"),
    }),
    "FLDDICT": ({**FIELD_SLOTS, **fields("BUPDATE", "CUPDATE")}, {
        "INIT": dictionary_field_init, "_VALUE": dictionary_field_write,
    }),
    "INDEX": (fields("OTABLE", "CNAME", "CKEYEXP", "BKEYEXP", "LUNIQUE", "NORDER", "LOPEN"), {
        "INIT": index_init, "BUILD": index_build, "OPEN": index_open, "CLOSE": index_close,
        "SEEK": index_seek, "REINDEX": index_rebuild,
    }),
    "DBF": (DBF_SLOTS, DBF_METHODS),
    "FLD": (FIELD_SLOTS, FIELD_METHODS),
    "FLDVIRT": ({**FIELD_SLOTS, **fields("CEXP", "BEXP", "BUPDATE", "CUPDATE")}, {
        **FIELD_METHODS, "INIT": virtual_init, "VALUE": virtual_read, "_VALUE": virtual_write,
        "FLDEXP": partial(field_descriptor, field="CEXP"),
    }),
    "ORELATION": (fields("OPARENTTABLE", "OPARENTFIELD", "OCHILDTABLE", "OCHILDINDEX"),
                  {"INIT": relation_init}),
}
DB_PARENTS = {"FLDVIRT": "FLD", "FLDDICT": "FLD", "DBFSCOPE": "DBF"}
