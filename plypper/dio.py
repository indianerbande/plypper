"""DIO named windows and monitor colors."""

from functools import partial

from . import arrays
from .dio_dates import DIO_DATE_FUNCTIONS
from .memfile import decode_mem
from .oop_system import argument
from .terminal import color_attribute
from .tool_screen import color_window


COLOR_NAMES = """
BackgroundColor WinTextColor WinBorderColor WinTitleColor MenuBarTextColor MenuBarSelColor
MenuBorderColor MenuTextColor MenuSelColor FuncNonSelColor FuncSelColor FuncNumColor MsgLineColor
SayInfoColor SayDataColor GetNonSelColor GetSelColor HelpBorderColor HelpTextColor EditTextColor
EditBorderColor EditTitleColor EditSelColor TopLeftColor TopCenterColor TopRightColor
MemoBorderColor MemoTextColor MemoEditColor
""".upper().split()


def color(vm, value=None, *, slot):
    old = vm.dio_colors.get(slot)
    if value is not None:
        vm.dio_colors[slot] = value
    return old


COLOR_FIELDS = """BCKGND WINTEX WINBRD WINTIT BARTEX BARSEL MENBRD MENTEX MENSEL FUNTEX FUNSEL FUNNUM
MSGTEX SAYINF SAYDAT GETTEX GETSEL HLPBRD HLPTEX EDTTEX EDTBRD EDTTIT EDTSEL TOPLFT TOPCTR TOPRGT MEMBRD
MEMTEX MEMEDT""".split()


def init_colors(vm, monitor=None):
    if monitor is None:
        monitor = vm.invoke("CHECKMONITORTYPE", [])
    values = {}
    if monitor in ("CVGA", "MVGA", "MONO"):
        paths = vm.work_areas.paths
        filename = "USER" + monitor if vm.invoke("FILE", ["USER" + monitor + ".MEM"]) else "DEF" + monitor
        values = decode_mem(paths.location(filename, ".MEM", search=True).read_bytes())
    for slot, field in zip(COLOR_NAMES, COLOR_FIELDS):
        vm.dio_colors[slot] = values.get("DN_" + field, " " * 7)
    vm.set_option(32, False)
    vm.terminal.set_color(vm.dio_colors["BACKGROUNDCOLOR"])
    vm.terminal.scroll_rectangle(0, 0, 24, 79)
    vm.terminal.cursor(0, 0)


def color_group(vm, *values, read, write):
    palette = ""
    for slot in read:
        palette = vm.apply_binary("ADD", palette, vm.dio_colors.get(slot) if slot else "")
        palette += ","
    for slot, value in zip(write, values):
        if value is not None:
            vm.dio_colors[slot] = value
    return palette[:-1]


def put(vm, name, value):
    from .runtime import Cell
    vm.public.setdefault(name, Cell()).assign(value)


def variable(vm, name):
    while vm.find_memvar(name) is None:
        vm.signal_error(name, 1003, description="Variable does not exist", gencode=14,
                        substitute=False, retry=True)
    return vm.memvar(name).value


def window_key(name):
    return ("W_S" + name.upper())[:10]


def set_argument(ref, value):
    if hasattr(ref, "assign"):
        ref.assign(value)
    return value


def region(vm, top, left, bottom, right):
    terminal = vm.terminal
    if vm.library_profile in ("dioclip5", "diolib52", "dio4cl52"):
        return max(0, top), max(0, left), min(bottom, terminal.row_count - 1), min(right, terminal.column_count - 1)
    return (max(0, top), max(0, left), min(bottom + 1, terminal.row_count - 1),
            min(right + 2, terminal.column_count - 1))


def open_window(vm, name=None, y=None, x=None, height=None, width=None, style=None, title=None,
                border=None, text=None):
    name, title = argument(name), argument(title)
    t = vm.terminal
    h = set_argument(height, argument(height) - 1)
    w = set_argument(width, argument(width) - 1)
    left = set_argument(x, min(argument(x), 79 - w))
    top = argument(y)
    if top + h > 22:
        top = set_argument(y, max(0, 22 - h))
    bottom, right = top + h, left + w
    border_color, text_color = argument(border), argument(text)
    if border_color is None:
        border_color = set_argument(border, vm.invoke("WINBORDERCOLOR", []))
    if text_color is None:
        text_color = set_argument(text, vm.invoke("WINTEXTCOLOR", []))
    bounds = region(vm, top, left, bottom, right)
    earlier = vm.library_profile in ("dioclip5", "diolib52", "dio4cl52")
    # The 5.2 object linked with the reference runtime stores PRow() alongside Col().
    saved_row = vm.printer.row if earlier else t.row
    put(vm, window_key(name), [top, left, bottom, right, saved_row, t.col, t.cursor_style,
                               t.set_color(), t.save(*bounds)])
    if vm.find_memvar("W_WINDOW") is None:
        for key, value in (("W_NR", 0), ("W_W", [None] * 25), ("W_T", 0), ("W_L", 0), ("W_C", "w/n,n/w")):
            put(vm, key, value)
    depth = variable(vm, "W_NR") + 1
    put(vm, "W_NR", depth)
    put(vm, "W_WINDOW", name)
    vm.array_set(vm.memvar("W_W").value, depth, name)
    put(vm, "RDISP", top)
    put(vm, "CDISP", left)

    mode = argument(style, "S")[:1].upper()
    if not earlier:
        color_window(t, top + 1, left + 2, bounds[2], bounds[3], "N+/N")
    framed = mode != "N"
    if framed and earlier:
        vm.invoke("DISPBOX", [top, left, bottom, right, 2 if mode == "D" else 1, border_color])
    elif framed:
        edge = [top, left, bottom, right, border_color]
        if mode == "D":
            edge.append(True)
        vm.invoke("KANTE", edge)
    t.set_color(text_color)
    inset = int(framed)
    t.scroll_rectangle(top + inset, left + inset, bottom - inset, right - inset)
    if framed or not earlier:
        t.cursor(top + inset, left + inset)
    if isinstance(title, str) and title:
        if framed:
            start, end = "╣╠" if mode == "D" else "┤├"
            attr = border_color if earlier else vm.invoke("SWITCHCOLOR", [border_color])
            t.write(top, left + 2, start + title + end, color_attribute(attr) if attr else None)
        attr = vm.invoke("WINTITLECOLOR", [])
        t.write(top, left + 2 + inset, title, color_attribute(attr) if attr else None)
    return 0


def select_window(vm, name=None):
    stack = vm.memvar("W_W").value
    depth = variable(vm, "W_NR")
    if vm.memvar("W_WINDOW").value != vm.array_get(stack, depth):
        index = vm.invoke("ASCAN", [stack, name])
        vm.array_set(stack, depth + 1, vm.array_get(stack, index))
        arrays.delete(vm, stack, index)
    put(vm, "W_WINDOW", name)
    top, left = variable(vm, window_key(name))[:2]
    put(vm, "RDISP", top)
    put(vm, "CDISP", left)
    return 0


def close_window(vm, name=None):
    depth = variable(vm, "W_NR")
    if depth > 0:
        stack = vm.memvar("W_W").value
        if name is None:
            name = vm.memvar("W_WINDOW").value
        else:
            arrays.delete(vm, stack, vm.invoke("ASCAN", [stack, name]))
        put(vm, "W_NR", depth - 1)
        key = window_key(name)
        top, left, bottom, right, row, col, cursor, spec, screen = variable(vm, key)
        t = vm.terminal
        t.restore_screen(*region(vm, top, left, bottom, right), screen)
        t.set_color(spec)
        t.cursor(row, col)
        t.set_cursor_style(cursor)
        vm.release_memvar(key)
        if depth > 1:
            select_window(vm, stack[depth - 2])
    return 0


def dio_comp(vm):
    parts = vm.invoke("BLISERNUM", []).split("|")
    serial, release, owner = (parts + ["", "", ""])[:3]
    return release[:4].ljust(4) + (serial or "(none)")[:6].ljust(6) + (owner or "(unregistered)")[:40].ljust(40)


def zero_trim(vm, text):
    return set_argument(text, argument(text).rstrip("0"))


SAY_GET = ("SAYINFOCOLOR", "GETSELCOLOR", "GETNONSELCOLOR")
MENU = ("MENUTEXTCOLOR", "MENUSELCOLOR")

DIO_FUNCTIONS = {
    **DIO_DATE_FUNCTIONS,
    "OPENWIN": open_window, "CLOSEWIN": close_window, "SLCTWIN": select_window,
    "INITCOLORS": init_colors,
    "SAYGETCOLOR": partial(color_group, read=(*SAY_GET[:2], None, None, SAY_GET[2]), write=SAY_GET),
    "ACHOICECOLOR": partial(color_group, read=MENU, write=MENU),
    "BROWSECOLOR": partial(color_group, read=("EDITTEXTCOLOR", "EDITSELCOLOR", None, None, "EDITTEXTCOLOR"),
                           write=SAY_GET),
    "CHECKMONITORTYPE": lambda vm: "CVGA" if vm.invoke("ISCOLOR", []) else "MONO",
    "DIOCOMP": dio_comp, "GETVERS": lambda vm: vm.invoke("DIOCOMP", [])[:4],
    "LEADZERO": lambda vm, n, width: vm.str(n, width).strip().rjust(int(width), "0"),
    "ADDSPACE": lambda vm, s, width: s.strip(" ").ljust(int(width)), "ZEROTRIM": zero_trim,
}
for name in COLOR_NAMES:
    DIO_FUNCTIONS[name] = partial(color, slot=name)
DIO_FUNCTIONS.update({name[:10]: function for name, function in DIO_FUNCTIONS.items()})
