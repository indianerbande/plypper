"""OOP.LIB system settings, password state, text colors and VGA palette."""

from .numeric import NUMERIC_TYPES
from .oop_classes import new_instance
from .tool_screen import color_window, display_box
from .tool_video import vga_palette


COLOR_SLOTS = ("STANDARD", "ENHANCED", "BORDER", "BACKGROUND", "UNSELECTED")
MENU_SLOTS = ("HIGHLIGHT", "LOWLIGHT", "INACTIVE", "HOTKEYHIGH", "HOTKEYLOW",
              "MESSAGES", "ALERTS", "BACKGROUND", "SHADOWS")
NORMAL_COLORS = "W/N,N/W,N/N,N/N,N/W"
SYSTEM_COLORS = "W+/B,N/W,B/B,N+/B,W/B"
MENU_COLORS = "W+/R,W+/B,W/B,R+/R,BG+/B,N/W,RG+/RG,W/B,N+/N"
RGB_DEFAULTS = (
    (0, 0, 0), (0, 0, 40), (0, 40, 0), (0, 40, 40),
    (40, 0, 0), (40, 15, 30), (40, 40, 0), (40, 40, 40),
    (20, 20, 20), (20, 20, 60), (20, 60, 20), (20, 60, 60),
    (60, 20, 20), (60, 30, 50), (60, 60, 20), (60, 60, 60),
)


def argument(value, default=None):
    from .runtime import Accessor, Cell

    if isinstance(value, (Accessor, Cell)):
        if value.value is None and default is not None:
            value.assign(default)
        value = value.value
    return default if value is None else value


def token(vm, text, separator, number):
    return vm.tokens.select_token(text if isinstance(text, str) else "", separator, number)


def swap_colors(vm, spec=None, *_):
    spec = argument(spec, "")
    return token(vm, spec, "/", 2) + "/" + token(vm, spec, "/", 1)


def blink_colors(vm, spec=None, *_):
    spec = argument(spec, "")
    return token(vm, spec, "/", 1) + "*/" + token(vm, spec, "/", 2)


def edge_colors(vm, spec=None, *_):
    spec = argument(spec)
    background = token(vm, spec, "/", 2) or token(vm, spec, None, 1)
    background = background.translate({ord("+"): None, ord("*"): None})
    shadow = "N+" if background == "W" else "N"
    return f"{background}+/{background},{shadow}/{background}"


def draw_edge(vm, top=None, left=None, bottom=None, right=None, spec=None, double=None, reverse=None, *_):
    spec = edge_colors(vm, spec)
    light, dark = token(vm, spec, ",", 1), token(vm, spec, ",", 2)
    double, reverse = argument(double, False), argument(reverse, False)
    for flag in (double, reverse):
        if type(flag) is not bool:
            vm.signal_error("conditional", 1066, [flag], substitute=False)
    if reverse:
        light, dark = dark, light
    top, left, bottom, right = map(argument, (top, left, bottom, right))
    if all(type(n) in NUMERIC_TYPES for n in (top, left, bottom, right)):
        display_box(vm.terminal, top, left, bottom, right, 2 if double else 1, dark)
    color_window(vm.terminal, top, left, bottom, left, light)
    end = vm.apply_binary("SUBTRACT", right, 1)
    color_window(vm.terminal, top, left, top, end, light)


def configure_colors(vm, obj, spec=None, *_):
    spec = argument(spec)
    obj.values["COLORSPEC"] = spec
    for i, key in enumerate(COLOR_SLOTS, 1):
        obj.values[key] = token(vm, spec, ",", i)
    return obj


def save_colors(vm, obj, *_):
    obj.values["PRIORCOLOR"] = vm.terminal.set_color()
    return obj


def restore_colors(vm, obj, *_):
    vm.terminal.set_color(obj.values["PRIORCOLOR"])
    return obj


def set_colors(vm, obj, *_):
    vm.terminal.set_color(obj.values["COLORSPEC"])
    return obj


def colors(vm, *_):
    # The original Invert calls NewColor with no argument and clears all slots.
    return new_instance(vm, "COLORS", ("COLORSPEC", "PRIORCOLOR", *COLOR_SLOTS), {
        "NEWCOLOR": configure_colors, "DEFAULT": lambda v, o, *_: configure_colors(v, o, SYSTEM_COLORS),
        "SAVE": save_colors, "SET": set_colors, "RESTORE": restore_colors, "INVERT": lambda v, o, *_: configure_colors(v, o),
    })


def configure_menu_colors(vm, obj, spec=None, *_):
    for i, key in enumerate(MENU_SLOTS, 1):
        obj.values[key] = token(vm, argument(spec), ",", i)
    return obj


def menu_colors(vm, *_):
    return new_instance(vm, "MENUCOLORS", MENU_SLOTS, {
        "NEWMENUCOLORS": configure_menu_colors,
        "DEFAULT": lambda v, o, *_: configure_menu_colors(v, o, MENU_COLORS),
    })


def rgb_string(vm, red=None, green=None, blue=None, *_):
    chars = []
    for component in (red, green, blue):
        value = argument(component, 0)
        if type(value) in NUMERIC_TYPES:
            chars.append(vm.chr(int(value)))
        else:
            chars.append(vm.signal_error("CHR", 1104, [value]))
    return "".join(chars)


def register_in_range(vm, number):
    return vm.apply_binary("GREATER", number, -1) and vm.apply_binary("LESS", number, 16)


def set_color_register(vm, index=None, rgb=None, *_):
    index, rgb = argument(index, -1), argument(rgb, "\x00" * 3)
    if register_in_range(vm, index):
        components = []
        for offset in range(3):
            part = (rgb[offset:offset + 1] if isinstance(rgb, str)
                    else vm.signal_error("SUBSTR", 1110, [rgb, offset + 1, 1]))
            components.append(vm.asc(part))
        vga_palette(vm.terminal, int(index), *components)


def configure_palette(vm, obj, *_):
    obj.values["REGISTER"] = [rgb_string(vm, *channels) for channels in RGB_DEFAULTS]
    return obj


def apply_palette(vm, obj, *_):
    for index in range(16):
        set_color_register(vm, index, vm.array_get(obj.values["REGISTER"], index + 1))
    return obj


def update_register(vm, obj, index=None, red=None, green=None, blue=None, *_):
    index = argument(index)
    if register_in_range(vm, index):
        rgb = rgb_string(vm, red, green, blue)
        vm.array_set(obj.values["REGISTER"], index + 1, rgb)
        set_color_register(vm, index, rgb)
    return obj


def palette(vm, *_):
    return new_instance(vm, "PALETTE", "REGISTER", {
        "NEWPALETTE": configure_palette, "SETPALETTE": apply_palette, "SETREGISTER": update_register,
    })


# OOP.LIB captures SET(1) through SET(38), the count compiled into the library.
SET_COUNT = 38
EXTRA_SETTINGS = {13: False, 30: False, 38: True}


def system_option(vm, index=None, value=None, append=False, *_):
    if type(index) not in NUMERIC_TYPES:
        return None
    if index == 12:
        return vm.set_cancel(value)
    if index == 14:
        previous = vm.terminal.typeahead
        if type(value) in NUMERIC_TYPES:
            vm.terminal.set_typeahead(int(value))
            vm.terminal.typeahead = 0 if not value else max(15, int(value))
        return previous
    if index == 15:
        return vm.terminal.set_color(value)
    if index == 24:
        previous = vm.printer.target(value, append)
        return "" if previous == str(vm.printer.default) else previous
    if index in EXTRA_SETTINGS:
        if not hasattr(vm, "oop_set_options"):
            vm.oop_set_options = EXTRA_SETTINGS.copy()
        prior = vm.oop_set_options[index]
        if isinstance(value, str) and isinstance(prior, bool):
            value = value.upper().startswith("ON")
        if type(value) is type(prior):
            vm.oop_set_options[index] = value
        return prior
    return vm.set_option(index, value, append)


def save_settings(vm, obj, *_):
    storage = obj.values["SAVEFIELD"]
    for index in range(1, SET_COUNT + 1):
        vm.array_set(storage, index, system_option(vm, index))
    return obj


def apply_settings(vm, obj, field):
    for index in range(1, SET_COUNT + 1):
        value = vm.array_get(obj.values[field], index)
        system_option(vm, index, value)
    return obj


def default_settings(vm, obj, *_):
    settings = obj.values["SETFIELD"]
    for index, value in ((35, True), (32, False), (27, True), (16, 0), (4, "dd.mm.yy")):
        vm.array_set(settings, index, value)
    return obj


def configure_settings(vm, obj, *_):
    settings = [system_option(vm, index) for index in range(1, SET_COUNT + 1)]
    obj.values.update(SETFIELD=settings, SAVEFIELD=settings.copy())
    default_settings(vm, obj)
    return apply_settings(vm, obj, "SETFIELD")


def settings(vm, *_):
    return new_instance(vm, "SYSTEMSET", "SETFIELD", {
        "NEWSET": configure_settings, "DEFAULT": default_settings, "SAVESETS": save_settings,
        "REFRESHSETS": lambda v, o, *_: apply_settings(v, o, "SETFIELD"),
        "RESTORESETS": lambda v, o, *_: apply_settings(v, o, "SAVEFIELD"),
    }, readonly="SAVEFIELD")


def configure_system(vm, obj, *_):
    for field, cls, message in (("OCOLORS", "COLORS", "DEFAULT"), ("OPALETTE", "PALETTE", "NEWPALETTE"),
                                ("OMENUCOLOR", "MENUCOLORS", "DEFAULT"), ("OSETS", "SYSTEMSET", "NEWSET")):
        obj.values[field] = vm.get_member(vm.invoke(cls, []), message, [])
    obj.values.update(SUPERVISOR=False, SVPASSWORT="", DEBUG=False)
    return obj


def apply_system(vm, obj, *_):
    vm.get_member(obj.values["OPALETTE"], "SETPALETTE", [])
    vm.get_member(obj.values["OCOLORS"], "SET", [])
    return obj


def unset_system(vm, obj, *_):
    vm.terminal.set_color(NORMAL_COLORS)
    vga_palette(vm.terminal)
    return obj


def system(vm, *_):
    return new_instance(vm, "SYSTEM", "OCOLORS OPALETTE OMENUCOLOR OSETS SUPERVISOR SVPASSWORT DEBUG", {
        "NEWSYSTEM": configure_system, "SETSYSTEM": apply_system, "UNSETSYSTEM": unset_system,
    })


def make_system(vm, *_):
    from .runtime import Cell

    current = vm.find_memvar("OSYSTEM")
    if current is None or current.value is None:
        obj = vm.get_member(system(vm), "NEWSYSTEM", [])
        vm.public["OSYSTEM"] = Cell(obj)
        vm.get_member(obj, "SETSYSTEM", [])


def current_system(vm):
    cell = vm.find_memvar("OSYSTEM")
    if cell is None:
        return vm.signal_error("OSYSTEM", 1003, description="Variable does not exist", gencode=12)
    return cell.value


def is_supervisor(vm, *_):
    return vm.get_member(current_system(vm), "SUPERVISOR")


def set_supervisor(vm, password=None, *_):
    obj = current_system(vm)
    if vm.apply_binary("EQUAL", argument(password), vm.get_member(obj, "SVPASSWORT")):
        vm.member_reference(obj, "SUPERVISOR", None).assign(True)


def unset_supervisor(vm, *_):
    vm.member_reference(current_system(vm), "SUPERVISOR", None).assign(False)


def set_password(vm, *args):
    if is_supervisor(vm) and len(args) >= 2:
        obj = current_system(vm)
        if vm.apply_binary("EQUAL", argument(args[0]), vm.get_member(obj, "SVPASSWORT")):
            vm.member_reference(obj, "SVPASSWORT", None).assign(argument(args[1]))


OOP_SYSTEM_FUNCTIONS = {
    "SYSTEM": system, "MAKESYSTEM": make_system, "SYSTEMSET": settings,
    "ISSUPERVISOR": is_supervisor, "SETSUPERVISOR": set_supervisor, "UNSETSUPERVISOR": unset_supervisor,
    "SETSVPASSWORT": set_password, "COLORS": colors, "SWAPCOLORS": swap_colors, "BLINKCOLORS": blink_colors,
    "MENUCOLORS": menu_colors, "KANTE": draw_edge, "KANTENFARBE": edge_colors,
    "PALETTE": palette, "RGB2STRING": rgb_string, "SETCOLREG": set_color_register,
}
OOP_SYSTEM_FUNCTIONS.update({name[:10]: fn for name, fn in OOP_SYSTEM_FUNCTIONS.items()})
OOP_SYSTEM_REFERENCE_FUNCTIONS = {"KANTE", "SWAPCOLORS", "BLINKCOLORS", "BLINKCOLOR", "SETCOLREG", "RGB2STRING"}
