"""RCOOP text functions, local network information and database helpers."""

from functools import partial
from string import ascii_lowercase, ascii_uppercase

from .locking import TableLockedError
from .numeric import NUMERIC_TYPES
from .oop_classes import new_instance
from .oop_menus import arguments
from .oop_system import argument, draw_edge, edge_colors
from .rcoop_config import CONFIG_FUNCTIONS
from .rcoop_dialogs import DIALOG_FUNCTIONS
from .rcoop_errors import ERROR_FUNCTIONS
from .terminal import color_attribute


# Both installed libraries fold ASCII letters and preserve the other DOS bytes.
UPPER_CASE = str.maketrans(ascii_lowercase, ascii_uppercase)
LOWER_CASE = str.maketrans(ascii_uppercase, ascii_lowercase)


def assign(argument, value):
    if hasattr(argument, "assign"):
        argument.assign(value)
    return value


def convert(vm, value=None, *_):
    kind = vm.valtype(value)
    if kind == "C":
        return value
    if kind == "D":
        return vm.dates.render(value)
    if kind == "L":
        return "YES" if value else "NO"
    return vm.str(value).strip() if kind == "N" else ""


def first_upper(vm, value):
    first = value[:1] if isinstance(value, str) else vm.signal_error("LEFT", 1124, [value, 1])
    if not isinstance(first, str):
        return vm.signal_error("UPPER", 1102, [first])
    return first.translate(UPPER_CASE)


def upright(vm, text=None, *_):
    value = argument(text, "")
    first = first_upper(vm, value)
    # LEN still calls the error block when LEFT has accepted a substitute. The
    # installed RIGHT returns an empty suffix for a non-character source.
    width = vm.apply_binary("SUBTRACT", vm.len(value), 1)
    suffix = value[-int(width):] if isinstance(value, str) and type(width) in NUMERIC_TYPES and width > 0 else ""
    return assign(text, vm.apply_binary("ADD", first, suffix.translate(LOWER_CASE)))


def delete_ext(vm, text=None, *_):
    value = argument(text, "NIL")
    if vm.apply_binary("CONTAINS", ".", value):
        return assign(text, value.partition(".")[0])
    return value


def extension(vm, text=None, *_):
    value = argument(text, "NIL")
    result = value.partition(".")[2] if vm.apply_binary("CONTAINS", ".", value) else ""
    suffix = vm.find_memvar("SUFFIX")
    if suffix is not None:
        suffix.assign(result)
    return result


def leading_zero(vm, text=None, size=None, *_):
    size, value = argument(size), argument(text)
    if type(size) in NUMERIC_TYPES:
        width = max(0, int(size))
        prefix = "0" * width
    else:
        width = 0
        prefix = vm.signal_error("REPLICATE", 1106, ["0", size])
    number = vm.invoke("VAL", [value]) if isinstance(value, str) else vm.signal_error("VAL", 1098, [value])
    digits = vm.apply_binary("ADD", prefix, vm.str(number).lstrip())
    return assign(text, digits[-width:] if width else "")


def logical(vm, text=None, *_):
    value = argument(text)
    first = first_upper(vm, value) if value is not None else None
    assign(text, first)
    return first in ("1", "J", "Y")


def encrypt(vm, text=None, *_):
    value = argument(text)
    if vm.invoke("EMPTY", [value]):
        value = assign(text, " " * 10)
    digits = "".join(f"{n:03}" for n in value.encode("cp437"))
    return bytes(176 + int(digit) for digit in digits).decode("cp437")


def decrypt(vm, text=None, *_):
    encoded = argument(text, "").encode("cp437")
    digits = "".join(vm.str(n - 176, 1) for n in encoded)
    return "".join(vm.chr(vm.invoke("VAL", [digits[i:i + 3]])) for i in range(0, len(digits), 3))


def find_field(vm, entries=None, field=None, *_):
    target = vm.case_text((field or "").strip(" "), True)
    for index, obj in enumerate(entries, 1):
        if vm.case_text(vm.get_member(obj, "NAME").strip(" "), True) == target:
            return index
    return 0


def eval_object(vm, obj=None, *_):
    if vm.get_member(obj, "OBJECTTYPE") == "POPUPMENU":
        return vm.get_member(obj, "CHOOSE", [])


def net_info(vm, obj, *_):
    # The local Clipper Tools installation reports these values without NetWare.
    obj.values.update(ISNOVELL=vm.invoke("NNETWORK", []), VERSION="0.00", INFO="", SERIAL="", SFTLEVEL=0)
    return obj


def user_info(vm, obj, *_):
    obj.values.update(USERID="", STATIONNUMBER=0, NETADRLOG="", NETADRPHYS="", DEFAULTSERVER="", ISSUPERVISOR=False)
    return obj


def server_new(vm, obj, *args):
    obj.values["NAME"], = arguments(args, [None])
    return obj


def server_list(vm, obj, *_):
    obj.values["SERVER"] = []
    return obj


def retry(vm, action, attempts=10):
    for _ in range(attempts):
        try:
            if action():
                return True
        except TableLockedError:
            pass
        vm.inkey(0.5)
    return False


def net_use(vm, name, alias=None, shared=None, readonly=None, *_):
    def open_table():
        try:
            return vm.db_use(True, None, name, alias, shared is not False, readonly is True)
        except TableLockedError:
            vm.net_error(True)
            return False

    if not retry(vm, open_table):
        return False
    stem = name.partition(".")[0]
    for suffix in [".NTX", *(f".NT{i}" for i in range(10))]:
        if vm.invoke("FILE", [stem + suffix]):
            vm.db_set_index(stem + suffix)
    return True


def net_append(vm, *_):
    def append():
        try:
            vm.invoke("DBAPPEND", [])
        except ValueError as exc:
            if str(exc) != "Cannot lock the new DBF record":
                raise
            vm.net_error(True)
            return False
        return True
    return retry(vm, append)


def net_close(vm, alias=None, *_):
    areas = vm.work_areas
    previous = areas.selected
    if areas.select(alias):
        try:
            vm.db_select_area(alias)
            areas.close_area()
        finally:
            areas.select_area(previous)


def progress(vm, title, labels, top):
    screen = vm.terminal
    left = (screen.column_count - 43) // 2
    bottom, right = top + 7, left + 41
    vm.invoke("COLORWIN", [top + 1, left + 2, bottom + 1, right + 3, "N+/N"])
    attr = color_attribute("W+/B")
    screen.box_rectangle(top, left, bottom, right, "┌─┐│┘─└│", " ", attr)
    for row, text in enumerate([title, "", *labels]):
        screen.write(top + row + 1, left + 2, text, attr)
    draw_edge(vm, top, left, bottom, right, "B+/B")
    return left


def db_add_fields(vm, alias, fields, target, *_):
    top = (vm.terminal.row_count - 9) // 2 - 4
    labels = ["Selecting Area", "Reading Structure Info", "Scanning Fields", "Creating Temporary Database"]
    left = progress(vm, "Field Scan in progress ...", [(label + " ").ljust(34, ".") + " [ ]" for label in labels], top)
    vm.db_select_area(alias)
    schema = vm.work_areas.current.structure()
    vm.work_areas.create(target, schema + list(fields))
    for row in range(top + 3, top + 7):
        vm.terminal.write(row, left + 38, "√", color_attribute("GR+/B"))


def db_transfer(vm, source, target, *_):
    top = (vm.terminal.row_count - 9) // 2 + 4
    left = progress(vm, "Data Transfer in progress ...", ["Source:               Records:", "Target:               Records:",
                                                        "", "Status: " + "▒" * 30], top)
    areas = vm.work_areas
    with areas.transfer_source(source, areas.default_driver) as src:
        vm.db_use(True, None, target, "TARGET", True, False)
        target_area = areas.selected
        dest = areas.current
        try:
            for row, name, count in ((3, source, src.lastrec()), (4, target, dest.lastrec())):
                vm.terminal.write(top + row, left + 10, name, color_attribute("GR+/B"))
                vm.terminal.write(top + row, left + 33, str(count).rjust(7), color_attribute("GR+/B"))
            for rec in range(1, src.lastrec() + 1):
                width = int(30 * dest.lastrec() / src.lastrec())
                vm.terminal.write(top + 6, left + 10, "█" * width, color_attribute("W+/B"))
                src.go_to(rec)
                dest.append()
                for pos in range(1, len(src.structure()) + 1):
                    name = dest.structure()[pos - 1][0]
                    vm.put_field(dest, pos, src.field_get(src.field_pos(name)))
                vm.terminal.write(top + 4, left + 33, str(dest.lastrec()).rjust(7), color_attribute("GR+/B"))
        finally:
            areas.close_area()
    areas.select_area(target_area)


def class_factory(vm, *_, name, fields, method, handler):
    return new_instance(vm, name, fields, {method: handler})


RCOOP_PROCS_FUNCTIONS = {
    **CONFIG_FUNCTIONS, **DIALOG_FUNCTIONS, **ERROR_FUNCTIONS,
    "DBADDFIELDS": db_add_fields, "DBTRANSFER": db_transfer,
    "UPRIGHT": upright, "DELEXT": delete_ext, "EXTENSION": extension, "NAKEDINPUT": lambda vm, prompt="": vm.accept_line(prompt),
    "ENCRYPT": encrypt, "DECRYPT": decrypt, "LOGICAL": logical, "CONVERTX2C": convert, "LEADINGZERO": leading_zero,
    "KANTE": draw_edge, "KANTENFARBE": edge_colors, "FINDFIELD": find_field, "EVALOBJECT": eval_object,
    "NETUSE": net_use, "NETAPPEND": net_append, "NETCLOSE": net_close, "NETRLOCK": lambda vm: retry(vm, lambda: vm.invoke("RLOCK", [])),
    "NETFLOCK": lambda vm: retry(vm, lambda: vm.invoke("FLOCK", [])) or None,
}
for name, fields, method, handler in (
    ("NETWORK", "ISNETWORK ISNOVELL VERSION INFO SERIAL SFTLEVEL", "GETINFO", net_info),
    ("NETUSERDATA", "USERID STATIONNUMBER NETADRLOG NETADRPHYS DEFAULTSERVER ISSUPERVISOR", "READ", user_info),
    ("SERVER", "NAME", "NEW", server_new), ("SERVERLIST", "SERVER", "FIND", server_list),
):
    RCOOP_PROCS_FUNCTIONS[name] = partial(class_factory, name=name[:10], fields=fields, method=method, handler=handler)
