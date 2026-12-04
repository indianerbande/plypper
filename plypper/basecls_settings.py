"""Colors and captured SET options for the BASECLS SuperClass objects."""

from .oop_system import argument, system_option
from .terminal import COLOR_ALIASES, COLOR_NAMES, color_attribute


COLOR_FIELDS = ("STANDARD", "ENHANCED", "BORDER", "BACKGROUND", "UNSELECTED")

SET_FIELDS = (
    "EXACT", "FIXED", "DECIMALS", "DATE", "EPOCH", "PATH", "DEFAULT", "EXCLUSIVE",
    "SOFTSEEK", "UNIQUE", "DELETED", "CANCEL", "DEBUGGER", "TYPEAHEAD", "COLOR",
    "CURSOR", "CONSOLE", "ALTERNATE", "ALTERNFILE", "DEVICE", "PRINTER", "PRINTERFILE",
    "MARGIN", "BELL", "CONFIRM", "ESCAPE", "INSERT", "READEXIT", "INTENSITY",
    "SCOREBOARD", "DELIMONOFF", "DELIMITERS", "WRAP", "MESSAGELINE", "MESSAGECENTER",
)
SET_OPTIONS = dict(zip(SET_FIELDS, (*range(1, 21), *range(23, 38))))


def as_array(vm, value=None, *_):
    value = argument(value)
    if not isinstance(value, str):
        return vm.signal_error("AT", 1108, [",", value])
    return value.split(",")


def color_init(vm, obj, value=None, *_):
    obj.values["COLORSTORE"] = vm.terminal.set_color()
    color_write(vm, obj, value)
    return obj


def color_value(vm, obj, *_):
    return obj.values["COLORSTORE"]


def color_apply(vm, obj, *_):
    return vm.terminal.set_color(obj.values["COLORSTORE"])


def color_part(vm, obj, *_, index):
    parts = as_array(vm, obj.values["COLORSTORE"])
    return parts[index] if parts is not None else None


def color_component(token):
    token = COLOR_ALIASES.get(token, token)
    if token.isascii() and token.isdecimal():
        return int(token) & 15
    return COLOR_NAMES.index(token) if token in COLOR_NAMES else 0


def merge_color(old, update, index):
    update = "".join(update.upper().split())
    if not update:
        return old
    if update == "I":
        return "W/N" if index == 2 else old
    old_attribute = color_attribute(old)
    foreground, sep, background = update.replace("+", "").replace("*", "").partition("/")
    fore = color_component(foreground) if foreground else old_attribute & 15
    back = color_component(background) if sep and background else (old_attribute >> 4) & 7
    blink = "*" in update
    fore_modifiers = ("*" if blink else "") + ("+" if "+" in update or fore & 8 else "")
    return COLOR_NAMES[fore & 7] + fore_modifiers + "/" + COLOR_NAMES[back & 7] + ("*" if back & 8 else "")


def color_write(vm, obj, value=None, *_):
    value = argument(value)
    if not isinstance(value, str) or not value:
        return None
    previous = as_array(vm, obj.values["COLORSTORE"])
    for index, entry in enumerate(as_array(vm, value)[:len(previous)]):
        previous[index] = merge_color(previous[index], entry, index)
    obj.values["COLORSTORE"] = ",".join(previous)


def color_write_part(vm, obj, value=None, *_, index):
    value = argument(value)
    if isinstance(value, str):
        color_write(vm, obj, "," * index + value)


def settings_option(vm, index, value=None):
    if index in (12, 13, 15, 24):
        return system_option(vm, index, value)
    return vm.set_option(index, value)


def settings_get(vm, obj, *_):
    for name, index in SET_OPTIONS.items():
        obj.values[name] = settings_option(vm, index)
    return obj


def settings_restore(vm, obj, *_):
    for name, index in SET_OPTIONS.items():
        settings_option(vm, index, obj.values[name])
    return obj
