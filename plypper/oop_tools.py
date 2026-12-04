"""Path and value helpers exported by OOP.LIB."""

from .memo import character_value
from .numeric import parse_number


def del_path(vm, value=None, *_):
    length = vm.len(value)
    position = value.rfind("\\") + 1 if isinstance(value, str) else 0
    count = vm.apply_binary("SUBTRACT", length, position)
    if not isinstance(value, str):
        return vm.signal_error("SUBSTR", 1110, [value, position + 1, count])
    return vm.substr(value, position + 1, count)


def del_extension(vm, value=None, *_):
    has_dot = vm.apply_binary("CONTAINS", ".", value)
    if type(has_dot) is not bool:
        vm.signal_error("conditional", 1066, [has_dot], substitute=False)
    if not has_dot:
        return character_value(value)
    if not isinstance(value, str):
        return vm.signal_error("LEFT", 1124, [value, -1])
    return value[:value.rindex(".")]


def del_last_dir(vm, value=None, *_):
    from .runtime import Cell

    reference = value if isinstance(value, Cell) else None
    if reference is not None:
        value = reference.value
    if vm.valtype(value) != "C":
        return character_value(value)
    last = value.rfind("\\")
    previous = value.rfind("\\", 0, last)
    if last >= 0 and previous < 0:
        return value
    parent = value[:previous + 1] if last >= 0 else ""
    if reference is not None:
        reference.value = parent
    return parent


def cvt_to_char(vm, value=None, *_):
    kind = vm.valtype(value)
    if isinstance(value, str):
        return str(value)
    if kind == "N":
        return vm.str(value).strip(" ")
    if kind == "D":
        return vm.dates.render(value)
    if kind == "L":
        return "YES" if value else "NO"
    return {"A": "{ARRAY!}", "B": "{CODEBLOCK!}", "O": "{OBJECT!}"}.get(kind, "")


def cvt_to_num(vm, value=None, *_):
    if isinstance(value, str):
        return parse_number(value)
    if vm.valtype(value) == "N":
        return value
    return int(value is True)
