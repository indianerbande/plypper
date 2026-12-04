"""Registry DBF records, dotted registry paths and the registry browser."""

from .memo import character_value
from .oop_system import argument
from .rcoop_dialogs import assign_reference
from .oop_menus import put
from .rcoop_profile import assign, create, read_form, widget
from .rcoop_tables import db_schema


def binary_id(vm, path=None, *_):
    path = "" if path is None else path
    parts = []
    for token in path.split("."):
        if token:
            parts.append(vm.chr(int(vm.invoke("VAL", [token]))))
    return "".join(parts)[:255].ljust(255, "\0")


def dotted_id(vm, binary=None, *_):
    data = (binary or "").split("\0", 1)[0].encode("cp437")
    return ".".join(f"{n:02}"[-2:] for n in data)


ENTRY_FIELDS = (
    "ID NAME VALUE VALUETYPE INFO HIDDEN SYSTEM READONLY EDITNOW NODELETE OBJECTTYPE "
    "FORMAT MINIMUM MAXIMUM DEFAULT PREBLOCK POSTBLOCK"
).split() + [f"RESERVED{i}" for i in range(1, 10)]


def entry_read(vm, obj, *_):
    for name in ENTRY_FIELDS:
        obj.values[name] = character_value(vm.work_areas.field_get(None, name))
    return obj


def entry_write(vm, obj, *_):
    for name in ENTRY_FIELDS:
        value = obj.values[name]
        if value is not None:
            vm.work_areas.field_put(None, name, value)
    return obj


def family_level(vm, obj, *_):
    return assign(obj, GENERATION=obj.values["ID"].count("."))


def family_mother(vm, obj, *_):
    v = obj.values
    return assign(obj, MOTHER=v["ID"].rsplit(".", 1)[0] if v["GENERATION"] else "")


def count_relations(vm, obj, *, sisters=False):
    v = obj.values
    parent = v["MOTHER"] if sisters else v["ID"]
    width = len(v["ID"]) + (0 if sisters else 3)
    count = 0
    area = vm.work_areas.current
    if area.table is not None and area.record_count():
        saved = area.recno()
        try:
            area.go_top()
            while not area.eof():
                path = dotted_id(vm, vm.work_areas.field_get(None, "ID"))
                count += path.startswith(parent) and len(path) == width
                area.skip()
        finally:
            area.go_to(saved)
    v["SISTERS" if sisters else "CHILDREN"] = count
    return obj


def family_position(vm, obj, *_):
    return assign(obj, POSITION=vm.invoke("VAL", [vm.invoke("TOKEN", [obj.values["ID"], "."])]))


def family_new(vm, obj, path=None, *_):
    obj.values["ID"] = argument(path, "")
    family_level(vm, obj)
    family_mother(vm, obj)
    count_relations(vm, obj)
    count_relations(vm, obj, sisters=True)
    return family_position(vm, obj)


def family_goto(vm, obj, *_):
    if vm.invoke("LASTREC", []) and not vm.invoke("DBSEEK", [obj.values["MOTHER"]]):
        vm.invoke("DBGOTO", [None])
    return obj


def family_view(vm, obj, *_):
    v = obj.values
    body = "|".join(
        f"{name.title()} {'.' * (13 - len(name))} {v[name]}"
        for name in ("MOTHER", "SISTERS", "CHILDREN", "GENERATION", "POSITION")
    )
    vm.invoke("NACHFRAGE", ["Family of " + v["ID"], body, [" OK "]])
    return obj


def registry_paths(obj):
    f = obj.values
    stem = f["SYSPATH"] + "\\" + f["NAME"] + "."
    return stem + f["EXTDBF"], stem + f["EXTNTX"]


def registry_new(vm, obj, filename=None, *_):
    value = argument(filename, "")
    name = vm.invoke("TOKEN", [value[:-4], "\\"]) if not vm.invoke("EMPTY", [value]) else "Registry"
    assign_reference(filename, name)
    path = vm.invoke("FINDSYSTABLE", [])
    assign(obj, NAME=name, EXTDBF="DBF", EXTNTX="NTX", SYSPATH=path, ISOPEN=False)
    return registry_check(vm, obj)


def registry_check(vm, obj, *_):
    obj.values["EXISTS"] = vm.invoke("FILE", [registry_paths(obj)[0]])
    if not obj.values["EXISTS"]:
        registry_create(vm, obj)
    return obj


def registry_open(vm, obj, *_):
    if not obj.values["ISOPEN"]:
        db, ntx = registry_paths(obj)
        vm.db_use(False, None, db)
        obj.values["ISOPEN"] = True
        if vm.invoke("FILE", [ntx]):
            vm.db_set_index(ntx)
        else:
            registry_index(vm, obj)
    return True


def registry_index(vm, obj, *_):
    vm.work_areas.current.create_index(registry_paths(obj)[1], "BINID2TEXT(ID)")
    return obj


def registry_close(vm, obj, *_):
    if obj.values["ISOPEN"]:
        vm.work_areas.close_area()
        obj.values["ISOPEN"] = False
    return obj


def registry_create(vm, obj, *_):
    if not obj.values["EXISTS"]:
        fields = (
            "ID:C:255 NAME:M:10 INFO:M:10 OBJECTTYPE:M:10 VALUE:M:10 VALUETYPE:C:1 INCLUDEOBJ:M:10 "
            "HIDDEN:L:1 SYSTEM:L:1 NODELETE:L:1 READONLY:L:1 EDITNOW:L:1 EDITNAME:L:1 "
            "FORMAT:M:10 MINIMUM:M:10 MAXIMUM:M:10 DEFAULT:M:10 PREBLOCK:M:10 POSTBLOCK:M:10"
        )
        fields += "".join(f" RESERVED{i}:M:10" for i in range(1, 10))
        vm.invoke("DBCREATE", [registry_paths(obj)[0], db_schema(fields)])
    registry_open(vm, obj)
    try:
        registry_add(vm, obj)
        for k, value in (
            ("NAME", "(Root)"),
            ("OBJECTTYPE", "ROOT"),
            ("READONLY", True),
            ("SYSTEM", True),
            ("NODELETE", True),
        ):
            vm.work_areas.field_put(None, k, value)
    finally:
        registry_close(vm, obj)
    return obj


def registry_add(vm, obj, value=None, *_):
    area = vm.work_areas.current
    if area.record_count() == 0:
        parent = ""
    elif isinstance(value, str):
        parent = dotted_id(vm, binary_id(vm, value))
    else:
        parent = dotted_id(vm, vm.work_areas.field_get(None, "ID"))
    family = vm.get_member(vm.invoke("FAMILY", []), "GETFAMILY", [parent])
    path = binary_id(vm, f"{parent}.{family.values['CHILDREN'] + 1}")
    recno = area.recno()
    try:
        vm.invoke("DBAPPEND", [])
        if vm.valtype(value) == "O":
            vm.member_reference(value, "ID", None).value = path
            vm.get_member(value, "PUT", [])
        else:
            vm.work_areas.field_put(None, "ID", path)
            vm.work_areas.field_put(None, "NAME", "(empty)")
        vm.invoke("DBCOMMIT", [])
    finally:
        area.go_to(recno)
    return obj


def registry_delete(vm, obj, *_):
    path = dotted_id(vm, vm.work_areas.field_get(None, "ID"))
    family = vm.get_member(vm.invoke("FAMILY", []), "GETFAMILY", [path])
    if vm.work_areas.field_get(None, "NODELETE"):
        vm.invoke("WAITFORKEY", ["Object can not be deleted"])
        return
    area = vm.work_areas.current
    area.go_top()
    while not area.eof():
        if dotted_id(vm, vm.work_areas.field_get(None, "ID")).startswith(path):
            area.delete()
        area.skip()
    area.pack()
    family_goto(vm, family)


def registry_browser(vm, obj, *_):
    from .terminal import color_attribute
    from .runtime import Cell

    colors = vm.get_member(vm.invoke("COLORSET", []), "DEFAULT", [])

    def color(name):
        return vm.get_member(vm.get_member(colors, name), "COLOR", [])

    header, normal, frame = color("HEADER"), color("STANDARD"), color("BORDER")
    selected = color_attribute(color("SELECTED"))
    bright = color("ENHANCED")
    put(vm, 0, 0, vm.center("Registry Editor", 78, True), header)
    put(vm, 1, 0, "  Registry:           Items:           Object:".ljust(78), normal)
    put(vm, 2, 0, "  Item ID#:".ljust(78), normal)
    for start, end, title in ((3, 14, "Entries"), (15, 19, "Value"), (20, 22, "Description")):
        vm.terminal.box_rectangle(start, 0, end, 77, "┌─┐│┘─└│", " ", color_attribute(frame))
        put(vm, start, 2, title, frame)
    put(vm, 23, 0, " [F1] Help  [ESC] End".ljust(78), header)
    registry_open(vm, obj)
    area = vm.work_areas.current

    def current(name):
        return vm.work_areas.field_get(None, name)

    first = 0
    while True:
        rec = area.recno()
        area.go_top()
        ordered = []
        while not area.eof():
            ordered.append(area.recno())
            area.skip()
        if ordered:
            pos = ordered.index(rec) if rec in ordered else 0
            first = min(max(first, pos - 9), pos)
            for i, record in enumerate(ordered[first : first + 10]):
                area.go_to(record)
                path = dotted_id(vm, current("ID"))
                attr = (
                    0x19
                    if current("NODELETE")
                    else 0x1C
                    if current("READONLY")
                    else 0x1B
                    if current("SYSTEM")
                    else 0x1A
                )
                text = ("   " * path.count(".") + current("NAME"))[:76].ljust(76)
                vm.terminal.write(4 + i, 2, text[:74], selected if record == rec else attr)
            for i in range(len(ordered[first : first + 10]), 10):
                put(vm, 4 + i, 2, " " * 74, normal)
            area.go_to(ordered[pos])
            put(vm, 1, 12, obj.values["NAME"][:8], bright)
            put(vm, 1, 29, f"{len(ordered):8}", bright)
            put(vm, 2, 12, dotted_id(vm, current("ID"))[:65].ljust(65), bright)
            put(vm, 1, 47, current("OBJECTTYPE")[:31].ljust(31), bright)
            put(vm, 16, 2, (current("VALUE").strip() or "(none)")[:70].ljust(70), bright)
        else:
            put(vm, 4, 2, vm.center("(No Entries)", 76), normal)
        key = vm.inkey(0)
        if key == 27:
            return
        if ordered and key in (24, 5, 3, 18):
            target = min(len(ordered) - 1, max(0, pos + {24: 1, 5: -1, 3: 10, 18: -10}[key]))
            area.go_to(ordered[target])
        elif key == 31:
            area.go_top()
        elif key == 30:
            area.go_bottom()
        elif ordered and key == 32:
            family = vm.get_member(vm.invoke("FAMILY", []), "GETFAMILY", [dotted_id(vm, current("ID"))])
            family_view(vm, family)
        elif ordered and key == 7:
            family = vm.get_member(vm.invoke("FAMILY", []), "GETFAMILY", [dotted_id(vm, current("ID"))])
            children = family.values["CHILDREN"]
            contents = f" ( {children} Item(s) ) " if children else " "
            question = (
                "Do You want to delete '"
                + current("NAME").strip(" ")
                + "'| and all of its contents"
                + contents
                + "?"
            )
            if vm.invoke("NACHFRAGE", ["Delete Entry", question, [" No ", " Yes "]]) == "Yes":
                if (
                    vm.invoke("NACHFRAGE", ["Confirm Delete", "Please confirm deletion", [" No ", " Yes "]])
                    == "Yes"
                ):
                    registry_delete(vm, obj)
        elif ordered and key == 13:
            if any(current(field) for field in ("EDITNOW", "SYSTEM", "READONLY")):
                vm.invoke("WAITFORKEY", ["Object can not be edited"])
                continue
            field = Cell(current("NAME")[:255].ljust(255))
            left = 2 + 3 * dotted_id(vm, current("ID")).count(".")
            while True:
                fields = []
                vm.form.add(
                    fields,
                    4 + pos - first,
                    left,
                    field,
                    f"@S{max(1, 76 - left)} " + "X" * 255,
                    None,
                    name="CINPUT",
                    color=header,
                )
                read_form(vm, fields)
                field.value = field.value.strip(" ").replace(" ", "_")
                if "." in field.value:
                    vm.invoke("WAITFORKEY", ["The object name can not contain a '.'"])
                    continue
                if vm.terminal.last_key != 27:
                    vm.work_areas.field_put(None, "NAME", field.value)
                break
        elif ordered and key == 22:
            types = [
                "Alias",
                "Application",
                "Computer",
                "Directory",
                "Group",
                "Network",
                "Privilege",
                "Profile",
                "Program",
                "Server",
                "Template",
                "Trustee",
                "User",
                "Variable",
                "Volume",
            ]
            parent = current("OBJECTTYPE")
            if parent == "NETWORK":
                types = [
                    t
                    for t in types
                    if t in "Alias Computer Directory Group Server Template Variable Volume".split()
                ]
            elif parent != "ROOT":
                types.remove("Network")
            row = 5 + pos - first
            col = 2 + 3 * dotted_id(vm, current("ID")).count(".")
            popup = create(vm, "POPUPMENU", row, col)
            for title in types:
                vm.get_member(popup, "ADDITEM", [create(vm, "PROMPT", None, None, title)])
            vm.get_member(popup, "SETHEADER", ["Add ..."])
            while True:
                chosen = vm.get_member(popup, "CHOOSE", [False, True])
                if vm.last_key() in (13, 27):
                    break
            if chosen is not None:
                name = vm.get_member(chosen, "TEXT").strip(" ")
                entry = vm.invoke("REGENTRY", [])
                assign(entry, NAME=name, OBJECTTYPE=name.upper())
                registry_add(vm, obj, entry)


def registry_program(vm, *_):
    reg = create(vm, "REGISTRY")
    vm.set_memvar("OREGISTRY", reg)
    return registry_browser(vm, reg)


TREE_FUNCTIONS = {
    "BINID2TEXT": dotted_id,
    "TEXTID2BIN": binary_id,
    "_REG": registry_program,
    "REGENTRY": widget("REGENTRY", ENTRY_FIELDS, {"GET": entry_read, "PUT": entry_write}),
    "FAMILY": widget(
        "FAMILY",
        "ID MOTHER CHILDREN SISTERS GENERATION POSITION",
        {
            "GETFAMILY": family_new,
            "GETLEVEL": family_level,
            "GETMOTHER": family_mother,
            "GETPOSITION": family_position,
            "COUNTCHILDREN": count_relations,
            "COUNTSISTERS": lambda vm, obj, *_: count_relations(vm, obj, sisters=True),
            "GOTOMOTHER": family_goto,
            "VIEWFAMILY": family_view,
        },
        references={"GETFAMILY": (0,)},
    ),
    "REGISTRY": widget(
        "REGISTRY",
        "NAME EXTDBF EXTNTX SYSPATH EXISTS ISOPEN",
        {
            "NEW": registry_new,
            "CHECK": registry_check,
            "CREATE": registry_create,
            "OPEN": registry_open,
            "CLOSE": registry_close,
            "REINDEX": registry_index,
            "ADDENTRY": registry_add,
            "DELETEENTRY": registry_delete,
            "FINDENTRY": lambda vm, obj, *_: False,
            "TABLE": registry_browser,
        },
        references={"NEW": (0,)},
    ),
}
