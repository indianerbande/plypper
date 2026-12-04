"""Screen classes and SuperClass dispatch for RCOOP.LIB."""

from functools import partial

from .oop_classes import new_instance
from .oop_menus import make, put
from .oop_system import RGB_DEFAULTS, argument
from .tool_screen import color_window, display_box
from .tool_video import get_vga, vga_palette


def call(vm, obj, name, *args):
    return vm.get_member(obj, name, list(args))


def send(vm, obj, *args, method, byref):
    # Clipper DEFAULT writes to a caller's NIL variable when passed by reference.
    values = []
    for index, arg in enumerate(args):
        value = argument(arg)
        if value is None and index < len(byref):
            default = byref[index]
            if callable(default):
                default = default(vm, obj)
            value = argument(arg, default)
        values.append(value)
    return method(vm, obj, *values)


def factory(fields, methods, *, defaults_by_method=None):
    byref = defaults_by_method or {}
    handlers = {name: partial(send, method=fn, byref=byref.get(name, ())) for name, fn in methods.items()}
    return lambda vm, *_, name: new_instance(vm, name[:10], fields, handlers)


def defaults(*values):
    return [fallback if value is None else value for value, fallback in values]


def set_fields(obj, keys, values):
    obj.values.update(zip(keys.split(), values))
    return obj


def mark(vm, obj, *_, key, value, method):
    obj.values[key] = value
    return method(vm, obj)


def whole(vm):
    return (0, 0, vm.maxrow(), vm.maxcol())


def clip(vm, bounds):
    top, left, bottom, right = bounds
    return (min(vm.maxrow(), max(0, top)), min(vm.maxcol(), max(0, left)),
            min(vm.maxrow(), max(0, bottom)), min(vm.maxcol(), max(0, right)))


def restore(vm, bounds, data):
    top, left, bottom, right = clip(vm, bounds)
    count = 2 * (bottom - top + 1) * (right - left + 1)
    vm.terminal.restore_screen(top, left, bottom, right, data[:count])


def item_color(vm, obj, field):
    return call(vm, obj.values["COLOROBJECT"].values[field], "COLOR")


def color_item(vm, obj, fore=None, back=None, attribute=None, *_):
    values = defaults((fore, "W"), (back, "N"), (attribute, ""))
    obj.values["OBJECTTYPE"] = "COLORITEM"
    return set_fields(obj, "FORE BACK ATTRIBUTE", [vm.alltrim(value) for value in values])


def color_spec(vm, obj, *_, swap=False):
    f = obj.values
    fore, back = (f["BACK"], f["FORE"]) if swap else (f["FORE"], f["BACK"])
    return vm.apply_binary("ADD", vm.apply_binary("ADD", fore, f["ATTRIBUTE"]), vm.apply_binary("ADD", "/", back))


COLOR_FIELDS = ("STANDARD ENHANCED SELECTED UNSELECTED DISABLED BORDER BACKGROUND SHADOW ACCSELECTED ACCUNSELECTED "
                "ACCDISABLED MENSELECTED MENUNSELECTED MENDISABLED MENBORDER POPUPSELECTED POPUPUNSELECTED "
                "POPUPDISABLED POPUPBORDER HEADER FOOTER MESSAGES STATUSBAR").split()
COLOR_DEFAULTS = ("W/B W+/B W+/R BG+/B B+/B B+/B N/B N+/N R+/R R/W N+/W W+/R N/W N+/W W+/W W+/R N/W N+/W W+/W "
                  "B/W W+/W BG+/B N/W").split()


def set_colors(vm, obj, *args, from_text=True):
    for key, value in zip(COLOR_FIELDS, args):
        if value is None:
            continue
        if from_text:
            fore, back = (vm.invoke("TOKEN", [value, "/", i]).strip("+*") for i in (1, 2))
            attribute = vm.invoke("CHARREM", [fore + back + "/", value])
            value = make(vm, "COLORITEM", "SET", fore, back, attribute)
        obj.values[key] = value
    return obj


def default_colors(vm, obj, *_):
    obj.values["OBJECTTYPE"] = "COLORSET"
    return set_colors(vm, obj, *COLOR_DEFAULTS)


def rgb_get(vm, obj, index=None, *_):
    obj.values["OBJECTTYPE"] = "RGB"
    return set_fields(obj, "RED GREEN BLUE", [get_vga(vm.terminal, index, c) for c in "RGB"])


def rgb_set(vm, obj, index=None, *_):
    vga_palette(vm.terminal, index, *(obj.values[key] for key in ("RED", "GREEN", "BLUE")))
    return obj


def palette_new(vm, obj, *_):
    obj.values.update(OBJECTTYPE="COLORPALETTE", REGISTER=[make(vm, "RGB", "GETVALUE", i) for i in range(16)])
    return obj


def palette_modify(vm, obj, index=None, red=None, green=None, blue=None, *_):
    rgb = set_fields(vm.invoke("RGB", []), "RED GREEN BLUE", (red, green, blue))
    vm.array_set(obj.values["REGISTER"], vm.apply_binary("ADD", index, 1), rgb)
    return obj


def palette_set(vm, obj, *_, reset=False):
    for index in range(16):
        if reset:
            palette_modify(vm, obj, index, *RGB_DEFAULTS[index])
        call(vm, vm.array_get(obj.values["REGISTER"], index + 1), "SETVALUE", index)
    return obj


def palette_unset(vm, obj, *_):
    vga_palette(vm.terminal)
    return obj


def desk_new(vm, obj, title=None, footer=None, fill=None, *_):
    obj.values.update(COLOROBJECT=make(vm, "COLORSET", "DEFAULT"), BACKGROUND=None, ASAVED=None, CSAVED=None,
                      HEADERROW=0, FOOTERROW=vm.maxrow())
    return set_fields(obj, "HEADER FOOTER FILLER", defaults((title, ""), (footer, ""), (fill, "▒")))


def desk_show(vm, obj, *_):
    f = obj.values
    f["BACKGROUND"] = vm.savescreen(*whole(vm))
    for row in range(vm.maxrow() + 1):
        put(vm, row, 0, f["FILLER"] * (vm.maxcol() + 1), item_color(vm, obj, "BACKGROUND"))
    color = item_color(vm, obj, "BORDER")
    if not vm.empty(f["HEADER"]):
        put(vm, f["HEADERROW"] + 1, 0, vm.center(f["HEADER"], vm.maxcol() + 1, True), color)
        vm.invoke("KANTE", [f["HEADERROW"], 0, f["HEADERROW"] + 2, vm.maxcol(), color])
    if not vm.empty(f["FOOTER"]):
        put(vm, f["FOOTERROW"], 0, vm.center(f["FOOTER"], vm.maxcol() + 1, True), color)
    return obj


def desk_hide(vm, obj, *_):
    if obj.values["BACKGROUND"] is not None:
        restore(vm, whole(vm), obj.values["BACKGROUND"])
        obj.values["BACKGROUND"] = None
    return obj


def desk_down(vm, obj, *_):
    f = obj.values
    width = vm.maxcol()
    f.update(ASAVED=[], CSAVED=vm.savescreen(0, 0, 2, width))
    for row in range(vm.maxrow() + 1):
        f["ASAVED"].append(vm.savescreen(*clip(vm, (row + 3, 0, row + 3, width))))
        restore(vm, (row + 1, 0, row + 3, width), f["CSAVED"])
        put(vm, row, 0, " " * (width + 1), "W/N")
        vm.terminal.pause(20)
    return obj


def desk_back(vm, obj, *_):
    for row in range(vm.maxrow(), 2, -1):
        restore(vm, (row - 3, 0, row - 1, vm.maxcol()), obj.values["CSAVED"])
        restore(vm, (row, 0, row, vm.maxcol()), vm.array_get(obj.values["ASAVED"], row - 2))
        vm.terminal.pause(20)
    return obj


def fk_new(vm, obj, row=None, key_color=None, caption_color=None, *_):
    obj.values.update(KEYARRAY=[None] * 10, SAVEDSCREEN=None)
    return set_fields(obj, "ROW COLKEY COLDESCRIPT",
                      defaults((row, vm.maxrow()), (key_color, "W+/R"), (caption_color, "N/W")))


def fk_set(vm, obj, index=None, text=None, block=None, *_):
    return set_fields(obj, "NUMBER DESCRIPTION BLOCK", (index, (text or "")[:7].ljust(7), block))


def fk_add(vm, obj, index=None, text=None, block=None, *_, delete=False):
    if index is not None and 0 < index < 11:
        value = None if delete else make(vm, "FKEY", "SET", index, text, block)
        vm.array_set(obj.values["KEYARRAY"], index, value)
    return obj


def fk_bind(vm, obj, *_, clear=False):
    for i, key in enumerate((28, *range(-1, 8)), 1):
        if key == 0:
            continue
        if clear:
            vm.set_key(key, None)
        else:
            binding = vm.array_get(obj.values["KEYARRAY"], i)
            if binding is not None and vm.valtype(binding.values["BLOCK"]) == "B":
                vm.set_key(key, binding.values["BLOCK"])
    return obj


def fk_show(vm, obj, *_, hide=False):
    f = obj.values
    row = f["ROW"]
    bounds = row, 0, row, vm.maxcol()
    if hide:
        if f["SAVEDSCREEN"] is not None:
            restore(vm, bounds, f["SAVEDSCREEN"])
            f["SAVEDSCREEN"] = None
    else:
        f["SAVEDSCREEN"] = vm.savescreen(*bounds)
        put(vm, row, 0, " " * (vm.maxcol() + 1), f["COLDESCRIPT"])
        for i, key in enumerate(f["KEYARRAY"]):
            put(vm, row, i * 8, str((i + 1) % 10), f["COLKEY"])
            put(vm, row, i * 8 + 1, key.values["DESCRIPTION"] if key else "▒" * 7, f["COLDESCRIPT"])
    return obj


WINDOW_FIELDS = ("NAME HEADLINE FOOTLINE TOP LEFT BOTTOM RIGHT WIDTH HEIGHT ROWS COLUMNS COLORSPEC BACK CONTENT "
                 "CURSORROW CURSORCOL HITTOP HITLEFT HITBOTTOM HITRIGHT ISACTIVE ISNOTRAISED MAYWRAP HASSHADOW "
                 "HASDOUBLEBORDER HASSTATUS MOVES ROWDIR COLDIR CHGROWDIR CHGCOLDIR DELAY DELAYCOUNTER")


def win_check(vm, obj, *_):
    f = obj.values
    for start, end, size, reverse in (("TOP", "BOTTOM", vm.maxrow(), "CHGROWDIR"),
                                      ("LEFT", "RIGHT", vm.maxcol(), "CHGCOLDIR")):
        near, far = f[start] < 1, f[end] > size
        f[reverse] = near or far
        if not f["MAYWRAP"]:
            shift = (abs(f[start]) if near else 0) - (f[end] - size if far else 0)
            f[start] += shift
            f[end] += shift
            near, far = f[start] < 0, f[end] > size
        f["HIT" + start], f["HIT" + end] = near, far
    return obj


def win_new(vm, obj, name=None, top=None, left=None, bottom=None, right=None, spec=None, title=None, footer=None, *_):
    f = obj.values
    set_fields(obj, "NAME TOP LEFT BOTTOM RIGHT COLORSPEC HEADLINE FOOTLINE",
               defaults((name, ""), (top, 1), (left, 2), (bottom, vm.maxrow() - 1), (right, vm.maxcol() - 2),
                        (spec, "W+/B,B/W,B+/B,N+/N,W/B"), (title, name), (footer, None)))
    f.update(BACK="", CONTENT="", CURSORROW=0, CURSORCOL=0, ISACTIVE=False, ISNOTRAISED=False, MAYWRAP=False,
             HASSHADOW=True, HASDOUBLEBORDER=False, HASSTATUS=footer is not None)
    win_check(vm, obj)
    f.update(MOVES=False, ROWDIR=0, COLDIR=0, CHGROWDIR=False, CHGCOLDIR=False, DELAY=50, DELAYCOUNTER=0,
             WIDTH=f["RIGHT"] - f["LEFT"] + 1, HEIGHT=f["BOTTOM"] - f["TOP"] + 1)
    f.update(COLUMNS=f["WIDTH"] - 2, ROWS=f["HEIGHT"] - 4 - f["HASSTATUS"])
    return obj


def win_bounds(vm, obj, content=False):
    f = obj.values
    if content:
        return clip(vm, (f["TOP"] + 2, f["LEFT"] + 1, f["TOP"] + 2 + f["ROWS"], f["LEFT"] + 1 + f["COLUMNS"]))
    return clip(vm, (f["TOP"], f["LEFT"], f["BOTTOM"] + 1, f["RIGHT"] + 2))


def win_show(vm, obj, *_):
    f = obj.values
    top, left, bottom, right = (f[k] for k in ("TOP", "LEFT", "BOTTOM", "RIGHT"))
    colors = [vm.invoke("TOKEN", [f["COLORSPEC"], ",", i]) for i in range(1, 6)]
    for name, value in (("CHEADLINE", f["HEADLINE"]), ("CSTATUS", f["FOOTLINE"])):
        cell = vm.find_memvar(name)
        if cell is not None:
            cell.assign(value)
    if not f["ISACTIVE"]:
        f["BACK"] = vm.savescreen(*win_bounds(vm, obj))
    if f["HASSHADOW"]:
        color_window(vm.terminal, *clip(vm, (top, left + 2, bottom + 1, right + 2)), colors[3])
    display_box(vm.terminal, top, left, bottom, right, " " * 9, colors[0])
    vm.invoke("KANTE", [top + 1, left, bottom - int(f["HASSTATUS"]), right, colors[2],
                        f["HASDOUBLEBORDER"], f["ISNOTRAISED"]])
    if f["CONTENT"]:
        restore(vm, win_bounds(vm, obj, True), f["CONTENT"])
        f["CONTENT"] = ""
    for key, row, color in (("HEADLINE", top, colors[1]), ("FOOTLINE", bottom, colors[4])):
        if key == "HEADLINE" or f["HASSTATUS"]:
            title = vm.apply_binary("ADD", vm.apply_binary("ADD", " ", f[key]), " ")
            put(vm, row, left, vm.center(title, f["WIDTH"], True), color)
    f["ISACTIVE"] = True
    return obj


def win_hide(vm, obj, *_):
    f = obj.values
    if f["ISACTIVE"]:
        f["CONTENT"] = vm.savescreen(*win_bounds(vm, obj, True))
        restore(vm, win_bounds(vm, obj), f["BACK"])
        f["ISACTIVE"] = False
    return obj


def win_shift(vm, obj, row, col):
    f = obj.values
    win_hide(vm, obj)
    f["TOP"] += row
    f["BOTTOM"] += row
    f["LEFT"] += col
    f["RIGHT"] += col
    win_check(vm, obj)


def win_move(vm, obj, row=0, col=0, *_):
    win_shift(vm, obj, row, col)
    return win_show(vm, obj)


def win_pos(vm, obj, row=None, col=None, *_):
    f = obj.values
    f["CURSORROW"] = min(row or 0, f["ROWS"])
    # The installed class assigns the current row on the normal column path.
    f["CURSORCOL"] = f["ROWS"] if (col or 0) > f["COLUMNS"] else f["CURSORROW"]
    return obj


def win_scroll(vm, obj, lines=0, *_):
    f = obj.values
    end = f["TOP"] + 2 + f["ROWS"]
    vm.terminal.scroll_rectangle(f["TOP"] + 2, f["LEFT"] + 1, end, f["RIGHT"] - 1, lines)
    put(vm, f["TOP"] + 1 if lines < 0 else end, f["LEFT"] + 1, " " * f["COLUMNS"], f["COLORSPEC"])
    return obj


def win_line(vm, obj, *_):
    f = obj.values
    f["CURSORROW"] += 1
    f["CURSORCOL"] = 0
    if f["CURSORROW"] > f["ROWS"]:
        win_scroll(vm, obj, 1)
        f["CURSORROW"] = f["ROWS"]
    return obj


def win_say(vm, obj, value=None, color=None, picture=None, *_):
    f = obj.values
    kind = vm.valtype(value)
    if kind == "N":
        text = vm.str(value)
    elif kind == "D":
        text = vm.dates.render(value)
    elif kind == "L":
        text = ".T." if value else ".F."
    elif kind in ("C", "M"):
        text = str(value)
    else:
        text = {"U": "{Nil}", "A": "{Array}", "B": "{Block}", "O": "{Object}"}[kind]
    picture = "X" * len(text) if picture is None else picture
    while True:
        count = max(0, f["RIGHT"] - f["LEFT"] - f["CURSORCOL"] - 1)
        part, text = text[:count], text[count:]
        put(vm, f["TOP"] + 2 + f["CURSORROW"], f["LEFT"] + 1 + f["CURSORCOL"],
            vm.transform(part, picture), color or f["COLORSPEC"])
        f["CURSORCOL"] += len(part)
        if not text:
            return obj
        if f["COLUMNS"] <= 0:
            return vm.signal_error("array access", 1132, substitute=False)
        win_line(vm, obj)


def win_kick(vm, obj, row=None, col=None, *_):
    obj.values.update(ROWDIR=row or 0, COLDIR=col or 0, MOVES=bool(row or col))
    return obj


def win_on(vm, obj, *_):
    f = obj.values
    f["DELAYCOUNTER"] += 1
    if f["DELAYCOUNTER"] == f["DELAY"]:
        f["DELAYCOUNTER"] = 0
        win_shift(vm, obj, f["ROWDIR"], f["COLDIR"])
        for flag, direction in (("CHGROWDIR", "ROWDIR"), ("CHGCOLDIR", "COLDIR")):
            if f[flag]:
                f[direction] *= -1
                f[flag] = False
        win_show(vm, obj)
    return obj


SCREEN = {
    "COLORITEM": factory("OBJECTTYPE FORE BACK ATTRIBUTE", {
        "SET": color_item, "COLOR": color_spec, "SWITCHCOLOR": partial(color_spec, swap=True)},
        defaults_by_method={"SET": ("W", "N", "")}),
    "COLORSET": factory(["OBJECTTYPE", *COLOR_FIELDS], {
        "NEW": default_colors, "DEFAULT": default_colors, "SETASCHAR": set_colors, "SETASOBJ": partial(set_colors, from_text=False)}),
    "RGB": factory("OBJECTTYPE RED GREEN BLUE", {"GETVALUE": rgb_get, "SETVALUE": rgb_set}),
    "COLORPALETTE": factory("OBJECTTYPE REGISTER", {"NEW": palette_new, "SET": palette_set, "UNSET": palette_unset,
                                                      "MODIFY": palette_modify, "DEFAULT": partial(palette_set, reset=True)}),
    "DESKTOP": factory("COLOROBJECT BACKGROUND ASAVED CSAVED HEADER FOOTER HEADERROW FOOTERROW FILLER", {
        "NEW": desk_new, "SHOW": desk_show, "HIDE": desk_hide, "KICKDOWN": desk_down, "KICKBACK": desk_back}),
    "FKEY": factory("NUMBER BLOCK DESCRIPTION", {"SET": fk_set}, defaults_by_method={"SET": (None, "")}),
    "FKEYS": factory("ROW SAVEDSCREEN KEYARRAY COLKEY COLDESCRIPT", {
        "NEW": fk_new, "ADDKEY": fk_add, "DELETEKEY": partial(fk_add, delete=True), "SETKEYS": fk_bind,
        "UNSETKEYS": partial(fk_bind, clear=True), "SHOW": fk_show, "HIDE": partial(fk_show, hide=True)},
        defaults_by_method={"NEW": (lambda vm, obj: vm.maxrow(), "W+/R", "N/W"), "ADDKEY": (0,), "DELETEKEY": (0,)}),
    "WINDOW": factory(WINDOW_FIELDS, {"NEW": win_new, "SHOW": win_show, "HIDE": win_hide, "MOVE": win_move,
                                      "SAY": win_say, "SETPOS": win_pos, "NEWLINE": win_line, "SCROLL": win_scroll,
                                      "CHECK": win_check, "KICKIT": win_kick, "MOVEON": win_on},
                      defaults_by_method={"KICKIT": (0, 0), "SETPOS": (0, 0),
                                          "SAY": (None, lambda vm, obj: obj.values["COLORSPEC"].split(",")[0])}),
}



def function_key_demo(vm, *_):
    keys = make(vm, "FKEYS", "NEW")
    cell = vm.find_memvar("OTEST")
    if cell is not None:
        cell.assign(keys)
    for number, caption in ((1, "Hilfe"), (2, "Sichern"), (5, "Kopieren"), (10, "Menü")):
        call(vm, keys, "ADDKEY", number, caption)
    call(vm, keys, "SHOW")
    vm.inkey(0)
    call(vm, keys, "HIDE")
