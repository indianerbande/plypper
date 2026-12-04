"""DBACCESS and ALT classes of the installed RCOOP library."""

from functools import partial

from .dates import ClipperDate, EMPTY_DATE
from .locking import TableLockedError
from .oop_classes import new_instance
from .oop_menus import arguments


def factory(vm, *_, name, fields, methods):
    return new_instance(vm, name[:10], fields, methods)


def assign(vm, obj, *args, fields, defaults=None):
    names = fields.split()
    vals = arguments(args, defaults or [None] * len(names), write_back=defaults is not None)
    obj.values.update(zip(names, vals))
    return obj


def field_value(vm, obj, *args):
    name, value = arguments(args, [None, None])
    obj.values.update(FIELDNAME=name, VALUE=value, VALUETYPE=vm.valtype(value))
    return obj


def empty_list(vm, obj, *_, field):
    obj.values[field] = []
    return obj


def elements(vm, value):
    for i in range(1, vm.len(value) + 1):
        yield vm.array_get(value, i)


def field_position(vm, obj, *args, array):
    name, = arguments(args, [None])
    for i, member in enumerate(elements(vm, obj.values[array]), 1):
        if array == "FIELDS" and vm.valtype(member) != "O":
            continue
        if vm.get_member(member, "FIELDNAME") == vm.alltrim(name):
            return i
    return 0


def structure_read(vm, obj, *_):
    # The library constructs one FieldInfo per column but never adds it to Fields.
    for field in vm.invoke("DBSTRUCT", []):
        vm.get_member(vm.invoke("FIELDINFO", []), "SET", field)
    return obj


def structure_add(vm, obj, *args):
    field, = arguments(args, [None])
    if vm.valtype(field) == "O" and not field_position(vm, obj, vm.get_member(field, "FIELDNAME"), array="FIELDS"):
        vm.invoke("AADD", [obj.values["FIELDS"], field])
    return obj


def structure_delete(vm, obj, *args):
    name, = arguments(args, [""], write_back=True)
    name = vm.alltrim(name)
    index = field_position(vm, obj, name, array="FIELDS") if name else 0
    if index:
        fields = obj.values["FIELDS"]
        vm.invoke("ADEL", [fields, index])
        obj.values["FIELDS"] = [field for field in fields if field is not None]
    return obj


def structure_create(vm, obj, *args):
    name, = arguments(args, [None])
    schema = [[vm.get_member(field, key) for key in ("FIELDNAME", "FIELDTYPE", "FIELDLENGTH", "FIELDDECIMALS")]
              for field in elements(vm, obj.values["FIELDS"]) if vm.valtype(field) == "O"]
    if schema:
        vm.invoke("DBCREATE", [name, schema])
    return bool(schema)


def record_get(vm, obj, *_):
    fields = obj.values["FIELDVALUES"] = []
    db = vm.work_areas.current
    if db.table is not None:
        obj.values["RECNO"] = db.recno()
        for i, field in enumerate(db.table.fields, 1):
            fields.append(vm.get_member(vm.invoke("FIELDVALUE", []), "SET", [field.name, vm.get_db_field(i)]))
    return obj


def write_field(vm, index, value):
    area = vm.work_areas.current
    if index and area.shared and not area.locks.can_write(area.recno()):
        return vm.signal_error("", 1022, [], description="Lock required", gencode=38, subsystem=area.driver, substitute=False)
    return vm.put_db_field(index, value)


def record_put(vm, obj, *_):
    db = vm.work_areas.current
    if db.table is None:
        return []
    fields = obj.values["FIELDVALUES"]
    updates = []
    for field in elements(vm, fields):
        index = db.field_pos(vm.get_member(field, "FIELDNAME"))
        value = vm.get_member(field, "VALUE")
        if index:
            updates.append((index, value))
    if len(updates) != len(fields):
        return [True] * len(updates)
    return [write_field(vm, index, value) for index, value in updates]


def record_lock(vm, obj, *args):
    attempts, _ = arguments(args, [10, 1], write_back=True)
    while vm.apply_binary("GREATER", attempts, -1):
        if vm.work_areas.current.table is None:
            vm.quit()
        if vm.invoke("RLOCK", []):
            obj.values["LOCKED"] = True
            break
        attempts -= 1
        if args and hasattr(args[0], "value"):
            args[0].value = attempts
    return obj.values["LOCKED"]


def record_field(vm, obj, *args, write):
    name, value = arguments(args, [None, None])
    position = field_position(vm, obj, name, array="FIELDVALUES")
    if not write and not position:
        return None
    field = vm.array_get(obj.values["FIELDVALUES"], position)
    if write and vm.valtype(value) == vm.get_member(field, "VALUETYPE"):
        vm.member_reference(field, "VALUE", None).value = value
    return vm.get_member(field, "VALUE")


def index_new(vm, obj, *args):
    name, ext = arguments(args, [None, "NTX"])
    obj.values.update(FILENAME=None if name is None else vm.invoke("DELEXT", [name]), EXTENSION=ext)
    return obj


def index_condition(vm, obj, *args):
    _, text, unique = arguments(args, [None, "", False], write_back=True)
    # Both assignments use the ten-character linker symbol _CONDITION.
    obj.values.update(CONDITIONTEXT=text, USEUNIQUE=unique)
    return obj


def index_path(vm, obj):
    return vm.apply_binary("ADD", vm.apply_binary("ADD", obj.values["FILENAME"], "."), obj.values["EXTENSION"])


def index_check(vm, obj, *_):
    if vm.invoke("FILE", [index_path(vm, obj)]):
        obj.values["LEXISTS"] = True
    return obj


def index_create(vm, obj, *_):
    f = obj.values
    path = index_path(vm, obj)
    if vm.valtype(f["CONDITIONBLOCK"]) != "B":
        vm.get_member(f["CONDITIONBLOCK"], "EVAL", [])
    else:
        vm.invoke("DBCREATEINDEX", [path, f["CONDITIONTEXT"], f["CONDITIONBLOCK"], f["USEUNIQUE"]])
    return obj


def index_set(vm, obj, *_):
    exists = obj.values["LEXISTS"]
    if type(exists) is not bool:
        vm.signal_error("conditional", 1066, [exists], substitute=False)
    elif exists:
        vm.invoke("DBSETINDEX", [index_path(vm, obj)])
    return obj


def list_new(vm, obj, *_):
    obj.values.update(INDEXES=[], ACTIVEORDER=0, ALLOPEN=False)
    return obj


def list_add(vm, obj, *args):
    index, = arguments(args, [None])
    if vm.valtype(index) == "O":
        vm.invoke("AADD", [obj.values["INDEXES"], index])
    return obj


def order_action(vm, operation):
    names = {"DBCLEARINDEX": "ORDLISTCLE", "DBREINDEX": "ORDLISTREB"}
    if vm.work_areas.current.table is None:
        return vm.signal_error(names[operation], 2001, description="Workarea not in use", gencode=35,
                               subsystem="DBCMD", substitute=False, default=True)
    return vm.invoke(operation, [])


def list_open(vm, obj, *_):
    order_action(vm, "DBCLEARINDEX")
    f = obj.values
    f["ALLOPEN"] = False
    count = None
    for index in elements(vm, f["INDEXES"]):
        vm.get_member(index, "OPEN", [])
        if vm.get_member(index, "ISOPEN"):
            count = vm.apply_binary("ADD", count, 1)
    if f["INDEXES"]:
        f["ALLOPEN"] = count == len(f["INDEXES"])
    return obj


def list_order(vm, obj, *args):
    value, = arguments(args, [None])
    order = None
    if vm.valtype(value) == "N":
        order = value
    elif isinstance(value, str):
        for index in elements(vm, obj.values["INDEXES"]):
            if vm.alltrim(vm.get_member(index, "NAME")).upper() == vm.alltrim(value).upper():
                order = vm.get_member(index, "ORDER")
                break
    if order is not None:
        vm.invoke("DBSETORDER", [order])
    obj.values["ACTIVEORDER"] = order
    return obj


def action(vm, obj, *_, name):
    order_action(vm, name)
    return obj


def table_new(vm, obj, *args):
    name, path, alias = arguments(args, [None, None, None])
    file = path if vm.apply_binary("CONTAINS", ".", path) else vm.apply_binary("ADD", path, ".DBF")
    obj.values.update(TABLENAME=name, FILENAME=file, ALIASNAME=path if alias is None else alias, DRIVER="DBFNTX",
                      OPENCLAUSES=vm.get_member(vm.invoke("OPENCLAUSE", []), "SET", []), INDEXLIST=None,
                      CREATIONBLOCK=None, CREATIONSTR=None, WORKAREA=0, OPENED=False, EXISTING=False, LOCKED=False)
    return obj


def table_create(vm, obj, *_):
    block, expression = obj.values["CREATIONBLOCK"], obj.values["CREATIONSTR"]
    if vm.valtype(block) == "B":
        vm.eval(block)
    elif isinstance(expression, str):
        vm.eval(vm.evaluate_macro(expression))
    return obj


def table_check(vm, obj, *args):
    create, = arguments(args, [False], write_back=True)
    f = obj.values
    f["EXISTING"] = vm.invoke("FILE", [f["FILENAME"]])
    if not f["EXISTING"] and create:
        table_create(vm, obj)
    f["EXISTING"] = vm.invoke("FILE", [f["FILENAME"]])
    return obj


def table_open(vm, obj, *_):
    f, work = obj.values, vm.work_areas
    clauses = f["OPENCLAUSES"]
    retries = vm.get_member(clauses, "RETRIES")
    if f["EXISTING"] and not f["OPENED"]:
        while retries >= 0:
            try:
                opened = vm.db_use(vm.get_member(clauses, "OPENNEWAREA"), f["DRIVER"], f["FILENAME"], f["ALIASNAME"],
                                   vm.get_member(clauses, "OPENSHARED"), vm.get_member(clauses, "OPENREADONLY"))
            except TableLockedError:
                opened = False
            if opened:
                f["OPENED"] = True
                break
            retries -= 1
            vm.inkey(vm.get_member(obj, "RETRYDELAY"))
    if f["OPENED"]:
        f.update(ALIASNAME=work.alias(), WORKAREA=work.selected)
        if vm.valtype(f["INDEXLIST"]) == "O":
            vm.get_member(f["INDEXLIST"], "OPEN", [])
    else:
        f.update(ALIASNAME="", WORKAREA=0)
    return f["OPENED"]


def table_close(vm, obj, *_):
    f, work = obj.values, vm.work_areas
    if type(f["OPENED"]) is not bool:
        vm.signal_error("conditional", 1066, [f["OPENED"]], substitute=False)
    if f["OPENED"] and work.select(f["ALIASNAME"]):
        saved = work.selected
        work.close_area()
        work.select_area(saved)
        f.update(WORKAREA=0, OPENED=False)
    return not f["OPENED"]


def table_write(vm, obj, *_, append):
    f = obj.values
    vm.get_member(f["OPENCLAUSES"], "RETRIES")
    if f["OPENED"] and (append or vm.work_areas.select(f["ALIASNAME"])):
        # The installed methods test the application's private NTRIES. Their
        # local retry counter has another name and does not control this loop.
        while True:
            cell = vm.find_memvar("NTRIES")
            tries = cell.value if cell else vm.signal_error("NTRIES", 1003, description="Variable does not exist", gencode=12)
            if not vm.apply_binary("GREATER", tries, -1):
                break
            if append:
                vm.invoke("DBAPPEND", [])
                return True
            if vm.invoke("FLOCK", []):
                f["LOCKED"] = True
            else:
                vm.inkey(vm.get_member(obj, "RETRYDELAY"))
    return False if append else f["LOCKED"]


def db_info(vm, obj, *_):
    area = vm.work_areas.current
    tab = area.table
    stamp = EMPTY_DATE
    if tab and all(tab.header[i] for i in (2, 3)):
        year, month, day = tab.header[1:4]
        stamp = ClipperDate.from_parts(1900 + year + (100 if year < 80 else 0), month, day)
    obj.values.update(ALIASNAME=vm.work_areas.alias(), RECORDCOUNT=area.lastrec() if tab else 0,
                      RECORDPOINTER=area.recno() if tab else 0, RECORDSIZE=tab.record_size if tab else 0,
                      HEADERSIZE=len(tab.header) if tab else 0, FIELDCOUNT=len(tab.fields) if tab else 0,
                      DBSIZE=vm.invoke("DBFSIZE", []), HASMEMO=vm.invoke("ISDBT", []), LASTACCESS=stamp)
    return obj


def info_show(vm, obj, *_):
    vm.invoke("REITCOMSYSINIT", [])
    language = vm.find_memvar("_RCS_LANGUAGE") or vm.find_memvar("_RCS_LANGU")
    german = language is not None and language.value == "GER"
    labels = (("Bezeichneter Alias", "Anzahl Datensätze", "Aktiver Datensatz", "Satzlänge", "Headergröße",
               "Anzahl Felder", "Datenbankgröße", "Memo-Datei vorhanden", "Letzter Zugriff") if german else
              ("Named Alias", "Number of records", "Active record", "Record length", "Header length",
               "Number of fields", "Database size", "Existing Memo", "Last update"))
    f = obj.values
    values = [f["ALIASNAME"], *(vm.alltrim(vm.str(f[k])) for k in ("RECORDCOUNT", "RECORDPOINTER", "RECORDSIZE",
                                                                   "HEADERSIZE", "FIELDCOUNT", "DBSIZE")),
              ("Ja" if german else "Yes") if f["HASMEMO"] else ("Nein" if german else "No"),
              f["LASTACCESS"].dbf_text()]
    vm.invoke("NACHFRAGE", ["Info", "|".join((label + ":").ljust(22) + v for label, v in zip(labels, values)), [" OK "]])
    return obj


def translation_add(vm, obj, *args):
    value, = arguments(args, [None])
    vm.invoke("AADD", [obj.values["LIST"], value])
    return obj


def translate(vm, obj, *args):
    origin, = arguments(args, [None])
    equation = None
    for item in elements(vm, obj.values["LIST"]):
        if vm.apply_binary("EQUAL", vm.get_member(item, "ORIGIN"), origin):
            equation = vm.get_member(item, "EQUATION")
    return equation


def alt_read(vm, obj, *args):
    area, = arguments(args, [None])
    work = vm.work_areas
    target = work.select(area)
    if target:
        rows = []
        obj.values.update(AREA=area, RECORD=rows)
        for i, spec in enumerate(vm.invoke("DBSTRUCT", []), 1):
            field = vm.invoke("DBFIELD", [])
            field.values.update(NAME=spec[0].strip().upper(), VALUE=vm.get_db_field(i))
            rows.append(field)
        work.select_area(target)
    return obj


def alt_write(vm, obj, *_):
    target = vm.work_areas.select(obj.values["AREA"])
    if target:
        for field in elements(vm, obj.values["RECORD"]):
            pos = vm.invoke("FIELDPOS", [vm.get_member(field, "NAME")])
            write_field(vm, pos, vm.get_member(field, "VALUE"))
        vm.work_areas.select_area(target)
    return obj


def alt_field(vm, obj, *args, op):
    name, value = arguments(args, [None, None])
    fields = obj.values["RECORD"]
    pos = vm.invoke("FINDFIELD", [fields, name])
    if op == "INDEX":
        return pos
    if op == "GET":
        return vm.get_member(vm.array_get(fields, pos), "VALUE") if pos else None
    if pos:
        vm.array_set(fields, pos, value)
    return obj


def view(vm, *_):
    return vm.signal_error("array assign", 1133, description="Bound error", gencode=2, substitute=False)


classes = {
    "FIELDINFO": ("FIELDNAME FIELDTYPE FIELDLENGTH FIELDDECIMALS",
                  {"SET": partial(assign, fields="FIELDNAME FIELDTYPE FIELDLENGTH FIELDDECIMALS")}),
    "FIELDVALUE": ("FIELDNAME VALUE VALUETYPE", {"SET": field_value}),
    "OPENCLAUSES": ("RETRIES RETRYDELAY OPENSHARED OPENNEWAREA OPENREADONLY",
                    {"SET": partial(assign, fields="RETRIES RETRYDELAY OPENSHARED OPENNEWAREA OPENREADONLY",
                                    defaults=[10, 1, True, True, False])}),
    "INDEXCLAUSES": ("KEYSTRING KEYBLOCK ISUNIQUE", {"SET": partial(assign, fields="KEYSTRING KEYBLOCK ISUNIQUE")}),
    "INDEX": ("FILENAME EXTENSION LOPEN LEXISTS CONDITIONBLOCK CONDITIONTEXT USEUNIQUE",
              {"NEW": index_new, "SETCONDITION": index_condition, "CHECK": index_check, "CREATE": index_create, "SET": index_set}),
    "INDEXLIST": ("INDEXES ACTIVEORDER ALLOPEN",
                  {"NEW": list_new, "ADDINDEX": list_add, "OPEN": list_open, "CLOSE": partial(action, name="DBCLEARINDEX"),
                   "SETORDER": list_order, "REINDEX": partial(action, name="DBREINDEX")}),
    "STRUCTURE": ("FIELDS", {"NEW": partial(empty_list, field="FIELDS"), "READ": structure_read,
                             "ADDFIELD": structure_add, "DELETEFIELD": structure_delete,
                             "FIELDPOSITION": partial(field_position, array="FIELDS"), "CREATE": structure_create}),
    "RECORD": ("RECNO FIELDVALUES LOCKED", {"GET": record_get, "PUT": record_put, "LOCK": record_lock,
                                             "FIELDPOSITION": partial(field_position, array="FIELDVALUES"),
                                             "GETFIELD": partial(record_field, write=False), "PUTFIELD": partial(record_field, write=True)}),
    "TABLE": ("TABLENAME FILENAME ALIASNAME DRIVER OPENCLAUSES INDEXLIST CREATIONBLOCK CREATIONSTR DEFAULTBLOCK WORKAREA OPENED EXISTING LOCKED",
              {"NEW": table_new, "CHECK": table_check, "OPEN": table_open, "CLOSE": table_close,
               "LOCK": partial(table_write, append=False), "APPEND": partial(table_write, append=True), "CREATE": table_create}),
    "DBINFO": ("ALIASNAME RECORDCOUNT RECORDPOINTER RECORDSIZE HEADERSIZE FIELDCOUNT DBSIZE HASMEMO LASTACCESS",
               {"GET": db_info, "SHOW": info_show}),
    "DBTRANSLATION": ("LIST", {"NEW": partial(empty_list, field="LIST"), "ADD": translation_add, "TRANSLATE": translate}),
    "TRANSLATION": ("ORIGIN EQUATION", {"TRANSLATE": partial(assign, fields="ORIGIN EQUATION")}),
    "DBRECORD": ("AREA RECORD", {"READ": alt_read, "WRITE": alt_write, **{m: partial(alt_field, op=m) for m in ("GET", "PUT", "INDEX")}}),
    "DBFIELD": ("NAME VALUE", {}),
}
RCOOP_DATA_FUNCTIONS = {"VIEW": view}
for class_name, (fields, methods) in classes.items():
    create = partial(factory, name=class_name, fields=fields, methods=methods)
    RCOOP_DATA_FUNCTIONS[class_name] = RCOOP_DATA_FUNCTIONS[class_name[:10]] = create
