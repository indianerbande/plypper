"""SuperClass-backed OOP.LIB widgets for Clipper's text screen."""

from decimal import Decimal
from functools import partial

from .oop_classes import new_instance
from .terminal import color_attribute
from .tool_screen import display_box


def widget(vm, *_, name, fields, methods, readonly=()):
    return new_instance(vm, name, fields, methods, readonly=readonly)


def upper(vm, value):
    if not isinstance(value, str):
        return vm.signal_error("UPPER", 1102, [value])
    return vm.case_text(value, True)


def arguments(args, defaults, *, write_back=False):
    from .runtime import Cell
    values = []
    for i, default in enumerate(defaults):
        arg = args[i] if i < len(args) else None
        value = arg.value if isinstance(arg, Cell) else arg
        if value is None:
            value = default
            if write_back and isinstance(arg, Cell):
                arg.value = value
        values.append(value)
    return values


def system_color(vm, group, name):
    cell = vm.find_memvar("OSYSTEM")
    if cell is None:
        vm.signal_error("OSYSTEM", 1003, description="Variable does not exist", gencode=12)
        cell = vm.find_memvar("OSYSTEM")
    return vm.get_member(vm.get_member(cell.value, group), name)


def menu_color(vm, name):
    return system_color(vm, "OMENUCOLOR", name)


def make(vm, name, method, *args):
    return vm.get_member(vm.invoke(name, []), method, list(args))


def put(vm, row, col, text, color):
    if 0 <= row < vm.terminal.row_count and col < vm.terminal.column_count:
        if col < 0:
            text, col = text[-col:], 0
        vm.terminal.write(row, col, text, color_attribute(color.split(",")[0]))


def rect(fields):
    return tuple(fields[k] for k in ("TOP", "LEFT", "BOTTOM", "RIGHT"))


def shadow_bounds(vm, bounds):
    top, left, bottom, right = bounds
    bottom = vm.apply_binary("ADD", bottom, 1)
    right = vm.apply_binary("ADD", right, 2)
    last_row, last_col = vm.terminal.row_count - 1, vm.terminal.column_count - 1
    top = min(max(0, int(top)), last_row)
    left = min(max(0, int(left)), last_col)
    return top, left, min(max(top, int(bottom)), last_row), min(max(left, int(right)), last_col)


def panel(vm, bounds, color, shadow=None):
    top, left, bottom, right = bounds
    if shadow is not None:
        vm.invoke("COLORWIN", [top + 1, left + 2, bottom + 1, right + 2, shadow])
    display_box(vm.terminal, *bounds, " " * 9, color)


def border(vm, bounds, color, double=False, sunken=False):
    vm.invoke("KANTE", [*bounds, color, double, sunken])


def new_window(vm, obj, *args):
    vm.invoke("MAKESYSTEM", [])
    screen = vm.terminal
    defaults = [0, 0, screen.row_count - 1, screen.column_count - 1, screen.set_color(), menu_color(vm, "SHADOWS"), True]
    obj.values.update(zip("TOP LEFT BOTTOM RIGHT WINCOLOR SHADCOLOR SHOWSHADOW".split(), arguments(args, defaults)))
    return obj


def window_show(vm, obj, *_):
    fields = obj.values
    bounds = rect(fields)
    fields["BACKGROUND"] = vm.savescreen(*shadow_bounds(vm, bounds))
    panel(vm, bounds, fields["WINCOLOR"], fields["SHADCOLOR"] if fields["SHOWSHADOW"] else None)
    return obj


def window_hide(vm, obj, *_):
    fields = obj.values
    bounds = shadow_bounds(vm, rect(fields))
    if fields["BACKGROUND"]:
        vm.terminal.restore_screen(*bounds, fields["BACKGROUND"])
    return obj


def new_desktop(vm, obj, *args):
    title, footer, filler = arguments(args, ["", "", "░"], write_back=True)
    vm.invoke("MAKESYSTEM", [])
    obj.values.update(HEADLINE=title, FOOTLINE=footer, FILLER=filler, BACKGROUND="")
    return obj


def desktop_render(vm, obj, *_, save=False):
    fields = obj.values
    screen = vm.terminal
    width, height = screen.column_count, screen.row_count
    if save:
        fields["BACKGROUND"] = vm.savescreen(0, 0, height - 1, width - 1)
    fill = fields["FILLER"] * width
    fill_color = menu_color(vm, "BACKGROUND")
    message_color = menu_color(vm, "MESSAGES")
    position = min(width * height - 1, max(0, screen.row * width + screen.col))

    def write_at(row, text, color):
        nonlocal position
        # The installed object streams DEVOUT from the previous cursor.
        # The archived Desktop source positions the cursor before each DEVOUT.
        if not vm.oop_installed_desktop:
            position = row * width
        while text:
            line, col = divmod(position, width)
            if position == width * height - 1:
                put(vm, line, col, text[-1], color)
                break
            count = min(len(text), width - col)
            put(vm, line, col, text[:count], color)
            text = text[count:]
            position = min(position + count, width * height - 1)

    for row in range(height):
        write_at(row, fill, fill_color)
    for row, key in ((0, "HEADLINE"), (height - 1, "FOOTLINE")):
        title = fields[key]
        write_at(row, vm.center(title, width, True) if isinstance(title, str) else "", message_color)
    border(vm, (1, 0, height - 2, width - 1), system_color(vm, "OCOLORS", "STANDARD"))
    return obj


def desktop_hide(vm, obj, *_):
    if obj.values["BACKGROUND"]:
        vm.terminal.restore_screen(0, 0, vm.terminal.row_count - 1, vm.terminal.column_count - 1, obj.values["BACKGROUND"])
    return obj


def new_button(vm, obj, *args):
    vm.invoke("MAKESYSTEM", [])
    defaults = [1, 1, "", system_color(vm, "OCOLORS", "STANDARD"), False]
    obj.values.update(zip("ROW COLUMN TEXT TEXTCOLOR DEFAULT".split(), arguments(args, defaults)))
    return obj


def button_render(vm, obj, *_, pushed=False):
    fields = obj.values
    row, col, label, color = (fields[k] for k in ("ROW", "COLUMN", "TEXT", "TEXTCOLOR"))
    top = vm.apply_binary("SUBTRACT", row, 1)
    put(vm, row, col, label, vm.invoke("BLINKCOLORS", [color]) if pushed else color)
    border(vm, (top, col - 1, row + 1, col + len(label)), color, fields["DEFAULT"], pushed)
    return obj


def new_button_menu(vm, obj, *args):
    row, col, vertical, active = arguments(args, [1, 1, False, 1], write_back=True)
    obj.values.update(ROW=row, COLUMN=col - 2, VERTICAL=vertical, ACTIVE=active, TEXT=[], TEXTCOLOR=[], DEFAULT=[],
                      CURSOR=vm.terminal.cursor_style)
    return obj


def add_button(vm, obj, *args):
    label, color, selected = arguments(args, [None, None, False])
    if label is not None:
        if color is None:
            color = system_color(vm, "OCOLORS", "COLORSPEC")
        label, color, selected = arguments(args, [None, color, False], write_back=True)
        for key, value in (("TEXT", label), ("TEXTCOLOR", color.split(",")[0]), ("DEFAULT", selected)):
            obj.values[key].append(value)
    return obj


def navigate(key, active, count):
    if key in (4, 24):
        return active % count + 1
    if key in (19, 5):
        return (active - 2) % count + 1
    if key == 3:
        return count
    if key == 18:
        return 1
    return active


def button_event(vm, obj, *_):
    fields = obj.values
    count = vm.len(fields["TEXT"])
    if not count:
        return obj
    width = max(vm.len(label) for label in fields["TEXT"])
    buttons = []
    active = max(1, min(fields["ACTIVE"], count))
    vm.terminal.set_cursor_style(0)
    for i in range(count):
        row = fields["ROW"] + (3 * i if fields["VERTICAL"] else 0)
        col = fields["COLUMN"] + 2 + (0 if fields["VERTICAL"] else (width + 3) * i)
        button = make(vm, "BUTTON", "NEWBUTTON", row, col, vm.center(fields["TEXT"][i], width, True),
                      fields["TEXTCOLOR"][i], fields["DEFAULT"][i])
        buttons.append(button)
        button_render(vm, button)
    button_render(vm, buttons[active - 1], pushed=True)
    while True:
        key = vm.inkey(0)
        if key in (13, 27):
            break
        button_render(vm, buttons[active - 1])
        active = navigate(key, active, count)
        fields["ACTIVE"] = active
        button_render(vm, buttons[active - 1], pushed=True)
    fields["ACTIVE"] = 0 if key == 27 else active
    vm.terminal.set_cursor_style(fields["CURSOR"])
    return obj


def new_prompt(vm, obj, *args):
    vm.invoke("MAKESYSTEM", [])
    row, col, label, hotkey = arguments(args, [None] * 4)
    if hotkey is None:
        trimmed = vm.alltrim(label)
        hotkey = trimmed[:1] if isinstance(trimmed, str) else vm.signal_error("LEFT", 1124, [trimmed, 1])
    names = ("HIGHLIGHT", "LOWLIGHT", "INACTIVE", "HOTKEYHIGH", "HOTKEYLOW")
    defaults = [hotkey, *(menu_color(vm, k) for k in names)]
    hotkey, *colors = arguments(args[3:], defaults, write_back=True)
    obj.values.update(ROW=row, COLUMN=col, TEXT=label, HOTKEY=hotkey, SELECTABLE=True)
    obj.values.update(zip(names, colors))
    return obj


def prompt_render(vm, obj, *_, selected=False):
    fields = obj.values
    row, col, text = fields["ROW"], fields["COLUMN"], fields["TEXT"]
    hotkey = upper(vm, fields["HOTKEY"])
    text_upper = upper(vm, text)
    color = "HIGHLIGHT" if selected else ("LOWLIGHT" if fields["SELECTABLE"] else "INACTIVE")
    put(vm, row, col, text, fields[color])
    if fields["SELECTABLE"]:
        position = text_upper.find(hotkey)
        put(vm, row, col + position, fields["HOTKEY"], fields["HOTKEYHIGH" if selected else "HOTKEYLOW"])
    return obj


def new_prompt_menu(vm, obj, *args):
    row, col, vertical, active, box, double = arguments(args, [1, 1, False, 1, False, False], write_back=True)
    vm.invoke("MAKESYSTEM", [])
    obj.values.update(NAME="", ROW=row, COLUMN=col, VERTICAL=vertical, ACTIVE=active, LSHOWBOX=box, LBOXDOPPELT=double,
                      OPROMPT=[], CURSOR=vm.terminal.cursor_style, SPACING=1, PROMPTWIDTH=0, BACKGROUND="",
                      KOORTOP=0, KOORLEFT=0, KOORBOTTOM=0, KOORRIGHT=0)
    return obj


def menu_name(vm, obj, *args):
    obj.values["NAME"], = arguments(args, [None])
    return obj


def add_prompt(vm, obj, *args):
    label, *colors = arguments(args, [None] * 6)
    if label is None:
        return obj
    fields = obj.values
    prompts = fields["OPROMPT"]
    prompts.append(make(vm, "PROMPT", "NEWPROMPT", 0, 0, label, None, *colors))
    width = len(prompts) * fields["SPACING"]
    if fields["VERTICAL"]:
        width += sum(len(p.values["TEXT"]) for p in prompts) - fields["SPACING"]
    fields["PROMPTWIDTH"] = width
    return obj


def prompt_event(vm, obj, *_):
    fields = obj.values
    prompts = fields["OPROMPT"]
    if not prompts:
        return 0
    count = len(prompts)
    row, col = fields["ROW"], fields["COLUMN"]
    for i, prompt in enumerate(prompts):
        prompt.values.update(ROW=row if fields["VERTICAL"] else row + (i + 1) * fields["SPACING"] - 1, COLUMN=col)
        if fields["VERTICAL"]:
            col += len(prompt.values["TEXT"]) + fields["SPACING"]
    width = fields["PROMPTWIDTH"] if fields["VERTICAL"] else max(len(p.values["TEXT"]) for p in prompts)
    bounds = row - 1, fields["COLUMN"] - 2, row + (1 if fields["VERTICAL"] else count), fields["COLUMN"] + width + 1
    fields.update(zip(("KOORTOP", "KOORLEFT", "KOORBOTTOM", "KOORRIGHT"), bounds))
    fields["BACKGROUND"] = vm.savescreen(*shadow_bounds(vm, bounds))
    if fields["LSHOWBOX"]:
        base = menu_color(vm, "LOWLIGHT")
        panel(vm, bounds, base, menu_color(vm, "SHADOWS"))
        border(vm, bounds, base, fields["LBOXDOPPELT"])
    for prompt in prompts:
        prompt_render(vm, prompt)
    active = min(fields["ACTIVE"] or 1, count)
    prompt_render(vm, vm.array_get(prompts, active), selected=True)
    vm.terminal.set_cursor_style(0)
    while True:
        key = vm.inkey(0)
        if key == 27 or (key == 13 and prompts[active - 1].values["SELECTABLE"]):
            break
        previous = active
        active = navigate(key, active, count)
        if key not in (4, 24, 19, 5, 3, 18, 13):
            for i in range(count):
                index = (active - 1 + i) % count
                candidate = prompts[index].values
                if candidate["SELECTABLE"] and candidate["HOTKEY"].upper() == chr(key & 255).upper():
                    active = index + 1
                    break
        prompt_render(vm, prompts[previous - 1])
        prompt_render(vm, prompts[active - 1], selected=True)
        fields["ACTIVE"] = active
    for prompt in prompts:
        prompt_render(vm, prompt)
    vm.terminal.set_cursor_style(fields["CURSOR"])
    fields["ACTIVE"] = 0 if key == 27 else active
    return obj


def menu_hide(vm, obj, *_):
    fields = obj.values
    bounds = tuple(fields[k] for k in ("KOORTOP", "KOORLEFT", "KOORBOTTOM", "KOORRIGHT"))
    bounds = shadow_bounds(vm, bounds)
    if fields["BACKGROUND"]:
        vm.terminal.restore_screen(*bounds, fields["BACKGROUND"])
    return obj


def new_multi(vm, obj, *_):
    obj.values.update(MENUOBJECTS=[], LASTMENU=0, LASTPROMPT=0)
    return obj


def multi_add(vm, obj, *args):
    name, items, *options = arguments(args, [None] * 8)
    menu = make(vm, "PROMPTMENU", "NEWMENU", *options)
    obj.values["MENUOBJECTS"].append(menu)
    menu_name(vm, menu, upper(vm, name))
    for i in range(vm.len(items)):
        add_prompt(vm, menu, vm.array_get(items, i + 1))
    return obj


def multi_find(vm, obj, *args, hide=False):
    name, = arguments(args, [None])
    menus = obj.values["MENUOBJECTS"]
    for i in range(vm.len(menus)):
        menu = menus[i]
        if upper(vm, menu.values["NAME"]) == upper(vm, name):
            if hide:
                menu_hide(vm, menu)
                return obj
            prompt_event(vm, menu)
            return menu.values["ACTIVE"]
    return obj if hide else -1


def new_message(vm, obj, *args):
    vm.invoke("MAKESYSTEM", [])
    colors = ",".join(menu_color(vm, k) for k in ("MESSAGES", "ALERTS", "SHADOWS"))
    defaults = [" Drücken Sie eine Taste zum Weitermachen. ", "", 0, colors, True]
    obj.values.update(zip("MESSAGE HEADLINE TIMEOUT COLORS AUTORESTORE".split(), arguments(args, defaults, write_back=True)))
    obj.values["CURSOR"] = vm.terminal.cursor_style
    return obj


def lines(vm, value):
    count = value.count("|") + 1
    return [vm.invoke("TOKEN", [value, "|", index]) for index in range(1, count + 1)]


def message_show(vm, obj, *_):
    fields = obj.values
    screen = vm.terminal
    text = lines(vm, fields["MESSAGE"])
    extent = max(len(fields["HEADLINE"]), *map(len, text)) + 6
    top = (screen.row_count - 1 - len(text) - 2) // 2
    left = (screen.column_count - 1 - extent) // 2
    bounds = top, left, top + len(text) + 2, left + extent
    fields.update(zip(("TOP", "LEFT", "BOTTOM", "RIGHT"), bounds))
    fields["BACKGROUND"] = vm.savescreen(*shadow_bounds(vm, bounds))
    base, title, shadow = (vm.invoke("TOKEN", [fields["COLORS"], ",", i]) for i in (1, 2, 3))
    panel(vm, bounds, base, shadow)
    border(vm, (top + 1, left, bounds[2], bounds[3]), base)
    for i, line in enumerate(text, top + 2):
        put(vm, i, left + 3, line, base)
    put(vm, top, left, vm.center(fields["HEADLINE"], extent + 1, True), title)
    screen.set_cursor_style(0)
    vm.inkey(fields["TIMEOUT"])
    screen.set_cursor_style(fields["CURSOR"])
    if fields["AUTORESTORE"]:
        message_hide(vm, obj)
    return obj


def message_hide(vm, obj, *_):
    fields = obj.values
    top, left, bottom, right = rect(fields)
    top = vm.apply_binary("ADD", top, 1)
    base = vm.invoke("TOKEN", [fields["COLORS"], ",", 1])
    border(vm, (top, left, bottom, right), base, sunken=True)
    if vm.terminal.display:
        vm.terminal.pause(500)
    return window_hide(vm, obj)


def new_decision(vm, obj, *args):
    message, options, title, default, framed = arguments(args, [" ", [" OK "], " ", 1, True], write_back=True)
    vm.invoke("MAKESYSTEM", [])
    fields = obj.values
    fields.update(MESSAGE=message, OPTIONS=options, HEADLINE=title, DEFAULT=default, LBORDER=framed, NANSWER=0, CANSWER="")
    text = lines(vm, message)
    count = len(options)
    button_width = (max(map(len, options), default=0) + 3) * count - 1
    width = max(len(title), button_width, *map(len, text)) + 1
    height = len(text) + 7
    top, left = (vm.terminal.row_count - height) // 2, (vm.terminal.column_count - width) // 2 - 2
    bounds = top, left, top + height - 1, left + width + 2
    fields.update(zip(("TOP", "LEFT", "BOTTOM", "RIGHT"), bounds))
    fields["MAXWIDTH"] = width
    color = menu_color(vm, "MESSAGES")
    fields["OWINDOW"] = make(vm, "WINDOW", "NEWWINDOW", *bounds, color)
    menu = make(vm, "BUTTONMENU", "NEWMENU", top + len(text) + 4, left + (width - button_width) // 2 + 3, False, default)
    for caption in options:
        add_button(vm, menu, caption, color)
    fields["OBUTTONMENU"] = menu
    return obj


def decide(vm, obj, *_):
    fields = obj.values
    top, left, bottom, right = rect(fields)
    vm.get_member(fields["OWINDOW"], "SHOW", [])
    if fields["LBORDER"]:
        border(vm, (top + 1, left, bottom, right), "N/W")
    put(vm, top, left, vm.center(fields["HEADLINE"], fields["MAXWIDTH"] + 3, True), menu_color(vm, "ALERTS"))
    for i, line in enumerate(lines(vm, fields["MESSAGE"]), top + 2):
        put(vm, i, left + 2, line, menu_color(vm, "MESSAGES"))
    vm.get_member(fields["OBUTTONMENU"], "MENUEVENT", [])
    selected = fields["OBUTTONMENU"].values["ACTIVE"]
    fields["NANSWER"] = selected
    fields["CANSWER"] = fields["OPTIONS"][selected - 1].strip(" ") if selected else ""
    vm.get_member(fields["OWINDOW"], "HIDE", [])
    return obj


def new_progress(vm, obj, *args):
    vm.invoke("MAKESYSTEM", [])
    total, = arguments(args, [None])
    if total is not None:
        title, text = arguments(args[1:], ["System arbeitet", "Bitte einen Moment Geduld"], write_back=True)
        row = 15 + (text.count("|") if isinstance(text, str) else 0)
        col = (vm.terminal.column_count - 26) // 2 - 1
        obj.values.update(HEADLINE=title, TEXT=text, VALUE2DO=total, ROW=row, COLUMN=col,
                          OWINDOW=make(vm, "WINDOW", "NEWWINDOW", row, col, row + 4, col + 28, menu_color(vm, "ALERTS")),
                          OMESSAGE=make(vm, "MESSAGE", "NEWMESSAGE", text, title, Decimal("0.05"), None, False))
    return obj


def progress_show(vm, obj, *_):
    fields = obj.values
    row, col = fields["ROW"], fields["COLUMN"]
    vm.get_member(fields["OMESSAGE"], "SHOW", [])
    vm.get_member(fields["OWINDOW"], "SHOW", [])
    color = menu_color(vm, "ALERTS")
    border(vm, (row, col, row + 4, col + 28), color)
    put(vm, row + 1, col + 2, "           von           ", color)
    put(vm, row + 1, col + 17, vm.str(fields["VALUE2DO"], 10).lstrip(" ").ljust(10), color)
    put(vm, row + 2, col + 2, "              %          ", color)
    put(vm, row + 3, col + 2, "▒" * 25, menu_color(vm, "LOWLIGHT"))
    put(vm, row + 1, col + 2, vm.str(0, 10), color)
    put(vm, row + 2, col + 12, vm.str(0, 3), color)
    return obj


def progress_update(vm, obj, *args):
    current, = arguments(args, [0], write_back=True)
    fields = obj.values
    percent = vm.apply_binary("DIVIDE", 100 * current, fields["VALUE2DO"])
    row, col = fields["ROW"], fields["COLUMN"]
    color = menu_color(vm, "ALERTS")
    put(vm, row + 1, col + 2, vm.str(current, 10), color)
    put(vm, row + 2, col + 12, vm.str(percent, 3), color)
    put(vm, row + 3, col + 2, "█" * int(percent / 4), menu_color(vm, "LOWLIGHT"))
    return obj


def progress_hide(vm, obj, *_):
    vm.get_member(obj.values["OWINDOW"], "HIDE", [])
    vm.get_member(obj.values["OMESSAGE"], "HIDE", [])
    return obj


def yes_no(vm, title=None, message=None, default=None, *_):
    obj = make(vm, "DECISION", "NEWDECISION", message, [" Ja ", " Nein "], title, default)
    decide(vm, obj)
    return obj.values["CANSWER"].upper() or "OA"


def show_once(vm, *args, name, method):
    obj = make(vm, name, method, *args)
    vm.get_member(obj, "SHOW", [])


def popup(vm, row=None, col=None, active=None, *_):
    make(vm, "PROMPTMENU", "NEWMENU", row, col, False, active, True)


OOP_MENU_FUNCTIONS = {
    "DESKTOP": partial(widget, name="DESKTOP", fields="FILLER HEADLINE FOOTLINE", readonly="BACKGROUND",
                       methods={"NEWDESKTOP": new_desktop, "SHOW": partial(desktop_render, save=True),
                                "REFRESH": desktop_render, "HIDE": desktop_hide}),
    "WINDOW": partial(widget, name="WINDOW", fields="BACKGROUND TOP LEFT BOTTOM RIGHT WINCOLOR SHADCOLOR SHOWSHADOW",
                      methods={"NEWWINDOW": new_window, "SHOW": window_show, "HIDE": window_hide}),
    "BUTTON": partial(widget, name="BUTTON", fields="ROW COLUMN TEXT TEXTCOLOR DEFAULT",
                      methods={"NEWBUTTON": new_button, "SHOW": button_render, "PUSH": partial(button_render, pushed=True),
                               "RELEASE": button_render}),
    "BUTTONMENU": partial(widget, name="BUTTONMENU", fields="ROW COLUMN VERTICAL TEXT TEXTCOLOR DEFAULT ACTIVE CURSOR",
                          methods={"NEWMENU": new_button_menu, "ADDBUTTON": add_button, "MENUEVENT": button_event}),
    "PROMPT": partial(widget, name="PROMPT", fields="ROW COLUMN TEXT HOTKEY HIGHLIGHT LOWLIGHT INACTIVE HOTKEYHIGH HOTKEYLOW SELECTABLE",
                      methods={"NEWPROMPT": new_prompt, "SHOW": prompt_render, "LOWLITE": prompt_render,
                               "HILITE": partial(prompt_render, selected=True)}),
    "PROMPTMENU": partial(widget, name="PROMPTMENU",
                          fields="NAME ROW COLUMN VERTICAL OPROMPT ACTIVE CURSOR SPACING LSHOWBOX LBOXDOPPELT KOORTOP KOORLEFT KOORBOTTOM KOORRIGHT",
                          readonly="PROMPTWIDTH BACKGROUND",
                          methods={"NEWMENU": new_prompt_menu, "SETNAME": menu_name, "ADDPROMPT": add_prompt,
                                   "MENUEVENT": prompt_event, "HIDE": menu_hide}),
    "MULTIMENU": partial(widget, name="MULTIMENU", fields="MENUOBJECTS LASTMENU LASTPROMPT",
                         methods={"NEWMENU": new_multi, "ADDMENU": multi_add, "EVENT": multi_find,
                                  "HIDE": partial(multi_find, hide=True)}),
    "MESSAGE": partial(widget, name="MESSAGE", fields="HEADLINE MESSAGE TIMEOUT COLORS AUTORESTORE CURSOR",
                       readonly="BACKGROUND TOP LEFT BOTTOM RIGHT",
                       methods={"NEWMESSAGE": new_message, "SHOW": message_show, "HIDE": message_hide}),
    "DECISION": partial(widget, name="DECISION", fields="TOP LEFT BOTTOM RIGHT HEADLINE MESSAGE OPTIONS DEFAULT NANSWER CANSWER LBORDER",
                        readonly="OBUTTONMENU OWINDOW MAXWIDTH", methods={"NEWDECISION": new_decision, "DECIDE": decide}),
    "PROGRESS": partial(widget, name="PROGRESS", fields="HEADLINE TEXT VALUE2DO ROW COLUMN", readonly="OWINDOW OMESSAGE",
                        methods={"NEWPROGRESS": new_progress, "SHOW": progress_show, "HIDE": progress_hide, "UPDATE": progress_update}),
    "FENSTER": partial(show_once, name="WINDOW", method="NEWWINDOW"),
    "WAITFORKEY": partial(show_once, name="MESSAGE", method="NEWMESSAGE"),
    "MENUMASK": partial(show_once, name="DESKTOP", method="NEWDESKTOP"),
    "JANEIN": yes_no,
    "POPUP": popup,
}
