"""RCOOP profile objects, script files and user access levels."""

from .memo import character_value
from .oop_classes import new_instance
from .rcoop_dialogs import assign_reference
from .oop_system import argument
from .tpc_data import memo_lines


def widget(name, fields, methods=None, *, references=None):
    """Adapt SuperClass messages to the values of their Clipper arguments."""

    def bind(method, positions):
        def message(vm, obj, *args):
            return method(vm, obj, *(arg if i in positions else argument(arg) for i, arg in enumerate(args)))

        return message

    messages = {key: bind(method, (references or {}).get(key, ())) for key, method in (methods or {}).items()}

    def create(vm, *_):
        return new_instance(vm, name, fields, messages)

    return create


def create(vm, name, *args):
    return vm.get_member(vm.invoke(name, []), "NEW", list(args))


def read_form(vm, fields):
    if vm.form.scoreboard and "READMODAL" not in vm.routines:
        vm.terminal.write(0, max(0, vm.terminal.column_count - 20), "Ins" if vm.form.insert else "   ")
    return vm.invoke("READMODAL", [fields])


def normalized(vm, text):
    return vm.invoke("UPPER", [text])


def assign(obj, **values):
    obj.values.update(values)
    return obj


def find_child(vm, obj, collection, name):
    children = vm.get_member(obj, collection)
    for i in range(vm.len(children) - 1, -1, -1):
        if normalized(vm, children[i].values["NAME"]) == normalized(vm, name):
            return i + 1
    return 0


def find_section(vm, profile=None, section=None, *_):
    return find_child(vm, profile, "SECTION", section)


def find_variable(vm, section=None, name=None, *_):
    return find_child(vm, section, "VARIABLE", name)


def find_pair(vm, profile=None, section=None, name=None, *_):
    pos = find_section(vm, profile, section)
    return [pos, find_variable(vm, profile.values["SECTION"][pos - 1], name) if pos else 0]


def put(vm, obj, value=None, *_):
    return assign(obj, VALUE=character_value(value), TYPE=vm.valtype(value))


def variable_new(vm, obj, name=None, value=None, *_):
    obj.values["NAME"] = name
    return put(vm, obj, value)


def section_set(vm, obj, name=None, value=None, *_):
    pos = find_variable(vm, obj, name)
    children = obj.values["VARIABLE"]
    if pos:
        put(vm, children[pos - 1], value)
    else:
        children.append(create(vm, "VARIABLE", name, value))
    return obj


def section_get(vm, obj, name=None, *_):
    pos = find_variable(vm, obj, name)
    if pos:
        return obj.values["VARIABLE"][pos - 1].values["VALUE"]


def profile_set(vm, obj, section=None, name=None, value=None, *_):
    pos = find_section(vm, obj, section)
    children = obj.values["SECTION"]
    if not pos:
        children.append(create(vm, "SECTION", section))
    section_set(vm, children[pos - 1], name, value)
    return obj


def profile_get(vm, obj, section=None, name=None, *_):
    pos = find_section(vm, obj, section)
    if pos:
        return section_get(vm, obj.values["SECTION"][pos - 1], name)


def profile_any(vm, obj, name=None, position=None, *_):
    position = argument(position, 1)
    count = 0
    for section in obj.values["SECTION"]:
        for variable in section.values["VARIABLE"]:
            if normalized(vm, variable.values["NAME"]) == normalized(vm, name):
                count += 1
                if count == position:
                    return variable.values["VALUE"]


def display_profile(vm, profile, *_):
    for section in profile.values["SECTION"]:
        vm.qout("[" + section.values["NAME"] + "]")
        for variable in section.values["VARIABLE"]:
            vm.qout(variable.values["NAME"])
            vm.qqout("=")
            vm.qqout(variable.values["VALUE"])


def script_new(vm, obj, filename=None, *_):
    if argument(filename) is None:
        filename = assign_reference(filename, vm.invoke("DELEXT", [vm.exe_name()]) + ".SCR")
    else:
        filename = argument(filename)
    return assign(obj, FILENAME=filename, ENTRIES=[], REMARKS="")


def script_add(vm, obj, command=None, variable=None, param=None, *_):
    entry = vm.invoke("SCRIPTENTRY", [])
    assign(
        entry,
        COMMAND="" if command is None else command,
        VARIABLE="" if variable is None else variable,
        PARAMETER="" if param is None else param,
    )
    obj.values["ENTRIES"].append(entry)
    return obj


def script_find(vm, obj, command=None, variable=None, *_):
    target = tuple(assign_reference(value, normalized(vm, argument(value, ""))) for value in (command, variable))
    for i, entry in enumerate(obj.values["ENTRIES"], 1):
        if tuple(normalized(vm, entry.values[k]) for k in ("COMMAND", "VARIABLE")) == target:
            return i
    return 0


def script_parameter(vm, obj, command, variable, param=None, *, write=False):
    pos = script_find(vm, obj, command, variable)
    if not pos:
        operation = "Schreiben" if write else "Lesen"
        name = vm.apply_binary("ADD", command, " ")
        name = vm.apply_binary("ADD", name, variable)
        obj.values["REMARKS"] += f"SCRIPT: (Bei {operation}) Warnung, fehlender Eintrag '{name}'\r\n"
        return obj if write else ""
    entry = obj.values["ENTRIES"][pos - 1]
    if write:
        if not vm.invoke("EMPTY", [param]):
            entry.values["PARAMETER"] = param
        return obj
    return entry.values["PARAMETER"]


def script_read(vm, obj, additive=None, *_):
    if not argument(additive, False):
        obj.values["ENTRIES"] = []
    filename = obj.values["FILENAME"]
    if not vm.invoke("FILE", [filename]):
        return assign(obj, REMARKS=f"SCRIPT: (Init!) Datei {filename} nicht gefunden\r\n")
    obj.values["REMARKS"] = ""
    content = vm.invoke("MEMOREAD", [filename])
    if not vm.invoke("EMPTY", [content]):
        for i, line in enumerate(memo_lines(content), 1):
            line = line.strip(" ")
            words = [s for s in line.split(" ") if s]
            if line.startswith(";"):
                parts = ";", line[1:], ""
            elif not words:
                parts = "", "", ""
            elif normalized(vm, line).startswith(("SET", "ON")):
                if normalized(vm, line).startswith("SET") and "=" in line:
                    parts = (
                        vm.invoke("TOKEN", [line, " ", 1]),
                        vm.invoke("TOKEN", [line, " =", 2]),
                        vm.invoke("TOKEN", [line, "="]),
                    )
                else:
                    parts = words[0], (words[1] if len(words) > 1 else ""), " ".join(words[2:])
            else:
                obj.values["REMARKS"] += f"SCRIPT: Fehler in Zeile {i}, unbekannter Befehl '{line}'\r\n"
                parts = line, "", ""
            script_add(vm, obj, *(part.strip(" ") for part in parts))
    return obj


def script_write(vm, obj, *_):
    filename = obj.values["FILENAME"]
    path = vm.work_areas.paths.location(filename, "")
    if path.exists():
        backup = vm.work_areas.paths.location(vm.invoke("DELEXT", [filename]) + ".SC~", "")
        path.replace(backup)
    vm.set_option(17, False)
    try:
        vm.set_output_file(19, filename)
        vm.set_option(18, True)
        for i, entry in enumerate(obj.values["ENTRIES"]):
            line = " ".join(entry.values[key] for key in ("COMMAND", "VARIABLE", "PARAMETER"))
            (vm.qout if i else vm.qqout)(line)
    finally:
        vm.set_option(18, False)
        vm.set_output_file(19, "")
        vm.set_option(17, True)
    return obj


def display_log(vm, obj, hold=False, *_):
    if obj.values["REMARKS"]:
        vm.qout()
        vm.qout(obj.values["REMARKS"])
        vm.qout()
    if not argument(hold, False):
        obj.values["REMARKS"] = ""
    return obj


def level_find(vm, obj, name=None, *_):
    levels = obj.values["LEVELS"]
    if not vm.invoke("EMPTY", [argument(name)]) or vm.len(levels):
        name = assign_reference(name, normalized(vm, vm.alltrim(argument(name))))
        for i, value in enumerate(levels, 1):
            if value == name:
                return i
    return 0


def level_add(vm, obj, name=None, *_):
    if not vm.invoke("EMPTY", [argument(name)]):
        value = assign_reference(name, normalized(vm, vm.alltrim(argument(name))))
        if not level_find(vm, obj, value):
            obj.values["LEVELS"].append(value)
    return obj


def encode_levels(vm, obj=None, *_):
    values = vm.get_member(obj, "LEVELS")
    encoded = "".join(f"{len(value.strip(' ')):04d}"[-4:] + value.strip(" ") for value in values)
    return vm.invoke("ENCRYPT", [encoded])


def decode_levels(vm, text=None, *_):
    obj = create(vm, "LEVEL")
    text = vm.invoke("DECRYPT", [text])
    offset = 0
    while offset < len(text) - 1:
        size = int(vm.invoke("VAL", [text[offset : offset + 4]]))
        if size < 0:
            break
        level_add(vm, obj, text[offset + 4 : offset + 4 + size])
        offset += size + 4
    return obj


PROFILE_FUNCTIONS = {
    "PROFILE": widget(
        "PROFILE",
        "NAME SECTION",
        {
            "NEW": lambda vm, obj, name=None, *_: assign(obj, NAME=name, SECTION=[]),
            "SETVAR": profile_set,
            "GETVAR": profile_get,
            "GETANY": profile_any,
        },
        references={"GETANY": (1,)},
    ),
    "SECTION": widget(
        "SECTION",
        "NAME VARIABLE",
        {
            "NEW": lambda vm, obj, name=None, *_: assign(obj, NAME=name, VARIABLE=[]),
            "SETVAR": section_set,
            "GETVAR": section_get,
        },
    ),
    "VARIABLE": widget(
        "VARIABLE",
        "NAME VALUE TYPE",
        {
            "NEW": variable_new,
            "GET": lambda vm, obj, *_: obj.values["VALUE"],
            "PUT": put,
        },
    ),
    "FINDVARIABLE": find_variable,
    "FINDSECTION": find_section,
    "FINDVARINSECTION": find_pair,
    "GETSYSVAR": lambda vm, name=None, obj=None, *_: vm.get_member(obj, "GETANY", [name]),
    "DBG_VIEW": display_profile,
    "SCRIPT": widget(
        "SCRIPT",
        "FILENAME ENTRIES REMARKS",
        {
            "NEW": script_new,
            "ADD": script_add,
            "FIND": script_find,
            "READ": script_read,
            "WRITE": script_write,
            "GET": lambda vm, obj, cmd=None, name=None, *_: script_parameter(vm, obj, cmd, name),
            "SET": lambda vm, obj, cmd=None, name=None, val=None, *_: script_parameter(
                vm, obj, cmd, name, val, write=True
            ),
            "GETVAR": lambda vm, obj, name=None, *_: script_parameter(vm, obj, "SET", name),
            "SETVAR": lambda vm, obj, name=None, val=None, *_: script_parameter(
                vm, obj, "SET", name, val, write=True
            ),
            "CLEARLOG": lambda vm, obj, *_: assign(obj, REMARKS=""),
            "DISPLAYLOG": display_log,
        },
        references={"NEW": (0,), "READ": (0,), "FIND": (0, 1), "DISPLAYLOG": (0,)},
    ),
    "SCRIPTENTRY": widget("SCRIPTENTRY", "COMMAND VARIABLE PARAMETER"),
    "LEVEL": widget(
        "LEVEL",
        "LEVELS",
        {"NEW": lambda vm, o, *_: assign(o, LEVELS=[]), "ADD": level_add, "FIND": level_find},
        references={"ADD": (0,), "FIND": (0,)},
    ),
    "LEVEL2STR": encode_levels,
    "STR2LEVEL": decode_levels,
}
