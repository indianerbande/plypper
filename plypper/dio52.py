"""DIO4CL52 routines that differ from the later Clipper library."""

from .arrays import new_array
from .dio import DIO_FUNCTIONS, put, variable
from .numeric import NUMERIC_TYPES


def menu_init(vm):
    for name, value in (("M_ITEM", ""), ("M_CLOSING", False), ("M_HELPAV", False)):
        put(vm, name, value)
    vm.invoke("DIOCOMP", [])


def sub_level(vm, count=None, top=None, left=None, height=None, width=None, save=None):
    path = variable(vm, "M_ITEM")
    size = int(count) if type(count) in NUMERIC_TYPES else 0
    if size < 0:
        return vm.signal_error("array dimension", 1131, description="Bound error", gencode=2, substitute=False)
    put(vm, ("M_M" + path)[:10], new_array(vm, 4, size))
    put(vm, ("M_P" + path)[:10], [top, left, height, width, save is not None, count])
    vm.set_memvar("M_ITEM", path + "@")
    return path + "@"


def menu_item(vm, action=None, label=None, message=None, column=None):
    path = variable(vm, "M_ITEM")
    parent = path[:-1]
    index = vm.asc(path[-1:]) - ord("@") + 1
    vm.set_memvar("M_ITEM", parent + vm.chr(index + ord("@")))
    name = "M_M" + parent
    table = variable(vm, name[:10])
    fields = [action, label, message]
    if column is not None:
        fields.append(column)
    for row, value in enumerate(fields, 1):
        vm.array_set(vm.array_get(table, row), index, value)
    return name if column is not None else "U"


def pop_level(vm):
    path = variable(vm, "M_ITEM")
    vm.set_memvar("M_ITEM", path[:-1])
    return path[:-1] if path else None


def check_id(vm, value=None):
    # The C routine reads a fixed field at offset nine, without a length check.
    if not isinstance(value, str) or len(value) < 75:
        raise ValueError("DIO4CL52 CheckID requires a record of at least 75 bytes")
    high = low = 0
    for i, byte in enumerate(value[9:75].encode("cp437")):
        high ^= byte
        if i % 2 == 0:
            low ^= byte
    word = high << 8 | low
    return word - 65536 if word >= 32768 else word


def num_on(vm):
    vm.terminal.lock_state(32, True)


def num_off(vm):
    vm.terminal.lock_state(32, False)


def show_scoreboard(vm):
    if vm.form.scoreboard:
        terminal = vm.terminal
        row, col = terminal.row, terminal.col
        vm.invoke("DISPOUT", [vm.invoke("NATIONMSG", [7 if vm.form.insert else 8])])
        terminal.cursor(row, col)


DIO52_MENUS = {"MENUINIT": menu_init, "SUBLEVEL": sub_level, "MENUITEM": menu_item, "POPLEVEL": pop_level}

DIO52_FUNCTIONS = {
    **DIO_FUNCTIONS,
    "CURSORSTAT": lambda vm: bool(vm.terminal.cursor_style),
    "CHECKID": check_id,
    "NUMON": num_on,
    "NUMOFF": num_off,
    **DIO52_MENUS,
    "DIOCOMP": lambda vm: "0.99090000ACS  Antwerp Container Services NV".ljust(50),
}


# WCL 3.0 exports the calculator helper under its earlier spelling.
DIOLIB52_FUNCTIONS = {name: fn for name, fn in DIO52_FUNCTIONS.items() if name != "ZEROTRIM"}
DIOLIB52_FUNCTIONS["ZERORTRIM"] = DIO52_FUNCTIONS["ZEROTRIM"]

DIO_PRG_PROFILES = ("dioclip5", "diolib52")
DIO_PROFILES = {
    **dict.fromkeys(DIO_PRG_PROFILES, DIOLIB52_FUNCTIONS),
    "dio4cl52": DIO52_FUNCTIONS,
    "dio4cl53": DIO_FUNCTIONS,
}
