"""RCOOP buttons, prompts, menu bars and popups."""

from functools import partial

from .oop_menus import make, panel, put
from .tool_screen import display_box
from .rcoop_screen import call, clip, defaults, factory, item_color, mark, restore, set_fields


def button_colors(vm, obj, fore=None, back=None, acc=None, shadow=None, surface=None, *_):
    return set_fields(obj, "TEXTFORECOLOR TEXTBACKCOLOR ACCCOLOR SHADOWCOLOR BACKCOLOR",
                      defaults((fore, "W+"), (back, "B"), (acc, "R"), (shadow, "N+"), (surface, "N")))


def button_keys(vm, obj, prefix=None, start=None, end=None, *_):
    return set_fields(obj, "ACCKEY FOCUSKEYBEGIN FOCUSKEYEND", defaults((prefix, "&"), (start, "\x10"), (end, "\x11")))


def button_new(vm, obj, row=None, col=None, label=None, *_):
    obj.values.update(OBJECTTYPE="BUTTON", TOP=row, LEFT=col, TEXT=label, ACCELERATOR="", FOCUSSED=False, PRESSED=False)
    button_colors(vm, obj)
    return button_keys(vm, obj)


def parse_label(vm, text, key):
    display = vm.apply_binary("ADD", vm.apply_binary("ADD", " ", text), " ")
    pos = display.find(key)
    if pos >= 0:
        return display[:pos] + display[pos + 1:], pos + 1, display[pos + 1:pos + 2]
    return display, 0, ""


def button_display(vm, obj, *_):
    f = obj.values
    label, position, accelerator = parse_label(vm, f["TEXT"], f["ACCKEY"])
    if position:
        f["ACCELERATOR"] = vm.case_text(accelerator, True)
    row, col = f["TOP"], f["LEFT"]
    width = len(label)
    face, base = f["TEXTBACKCOLOR"], f["BACKCOLOR"]
    display_box(vm.terminal, row, col, row + 1, col + width, " " * 9, f["TEXTFORECOLOR"] + "/" + base)
    put(vm, row, col, label, f["TEXTFORECOLOR"] + "/" + face)
    if position:
        put(vm, row, col + position - 1, accelerator, f["ACCCOLOR"] + "/" + face)
    if not f["PRESSED"]:
        shadow = f["SHADOWCOLOR"] + "/" + base
        put(vm, row, col + width, "▄", shadow)
        put(vm, row + 1, col + 1, "▀" * width, shadow)
    if f["FOCUSSED"]:
        focus = face + "+/" + face
        put(vm, row, col, f["FOCUSKEYBEGIN"], focus)
        put(vm, row, col + width - 1, f["FOCUSKEYEND"], focus)
    return obj


def button_list(vm, obj, *_):
    obj.values.update(OBJECTTYPE="BUTTONLIST", BUTTON=[], ACTIVE=1, WRAP=True, LEAVEBYACC=True)
    return obj


def append(vm, obj, value=None, *_, field):
    obj.values[field].append(value)
    return obj


def current(vm, obj, field):
    return vm.array_get(obj.values[field], obj.values["ACTIVE"])


def select(vm, obj, *_, action=None, index=None, buttons=False):
    f = obj.values
    field = "BUTTON" if buttons else "ITEMS"
    last = len(f[field])
    old = current(vm, obj, field)
    if index is None:
        index = {"FIRST": 1, "LAST": last, "NEXT": f["ACTIVE"] + 1, "PREVIOUS": f["ACTIVE"] - 1}[action]
        wrap = f["WRAP" if buttons else "WRAPPABLE"]
        if index < 1:
            index = last if wrap else 1
        elif index > last:
            index = 1 if wrap else last
    call(vm, old, "KILLFOCUS" if buttons else "LOLITE")
    f["ACTIVE"] = index
    call(vm, current(vm, obj, field), "SETFOCUS" if buttons else "HILITE")
    return obj


def go_acc(vm, obj, key=0, *_):
    acc = vm.case_text(vm.invoke("CHR", [key]), True)
    for index, button in enumerate(obj.values["BUTTON"], 1):
        if button.values["ACCELERATOR"] == acc:
            select(vm, obj, index=index, buttons=True)
            return index
    return -1


def button_choose(vm, obj, *_):
    f = obj.values
    f["ACTIVE"] = max(1, f["ACTIVE"])
    for button in f["BUTTON"]:
        button.values.update(FOCUSSED=False, PRESSED=False)
        call(vm, button, "DISPLAY")
    call(vm, current(vm, obj, "BUTTON"), "SETFOCUS")
    while True:
        key = vm.inkey(0)
        if key == 27:
            return -1
        if key == 13:
            button = current(vm, obj, "BUTTON")
            call(vm, button, "PUSH")
            vm.inkey(0.25)
            call(vm, button, "RELEASE")
            return f["ACTIVE"]
        if key in (4, 19, 3, 18):
            select(vm, obj, action={4: "NEXT", 19: "PREVIOUS", 3: "LAST", 18: "FIRST"}[key], buttons=True)
        elif 32 < key < 128:
            pos = go_acc(vm, obj, key)
            if pos > 0 and f["LEAVEBYACC"]:
                return pos


def prompt_new(vm, obj, row=None, col=None, label=None, colors=None, content=None, ident=None, message=None, *_):
    text, position, accelerator = parse_label(vm, " " * 10 if label is None else label, "&")
    obj.values.update(OBJECTTYPE="PROMPT", TOP=row or 0, LEFT=col or 0, TEXT=text, ID=ident,
                      MESSAGETEXT=message, MESSAGEPOS=vm.set_option(36), MESSAGEBACK=None, MESSAGEISON=False,
                      ACCELERATOR=accelerator, ACCPOSITION=position, ACCKEY="&", CHECKKEY="√", DISABLED=False,
                      SELECTED=False, CHECKED=False, CONTENT=text if content is None else content,
                      COLOROBJECT=make(vm, "COLORSET", "DEFAULT") if colors is None else colors)
    return obj


def prompt_display(vm, obj, *_):
    f = obj.values
    state = "DISABLED" if f["DISABLED"] else ("SELECTED" if f["SELECTED"] else "UNSELECTED")
    f["TEXT"] = (f["CHECKKEY"] if f["CHECKED"] else " ") + f["TEXT"][1:]
    put(vm, f["TOP"], f["LEFT"], f["TEXT"], item_color(vm, obj, "POPUP" + state))
    row, col = vm.terminal.row, vm.terminal.col
    if f["ACCPOSITION"] > 0:
        put(vm, f["TOP"], f["LEFT"] + f["ACCPOSITION"] - 1, f["ACCELERATOR"], item_color(vm, obj, "ACC" + state))
    vm.terminal.cursor(row, col)
    return obj


def prompt_message(vm, obj, *_, hide=False):
    f = obj.values
    if hide:
        if f["MESSAGEBACK"] is not None:
            restore(vm, (f["MESSAGEPOS"], 0, f["MESSAGEPOS"], vm.maxcol()), f["MESSAGEBACK"])
            f["MESSAGEBACK"] = None
    elif f["MESSAGETEXT"] is not None:
        if f["MESSAGEPOS"] is None:
            f["MESSAGEPOS"] = vm.set_option(36)
        row = f["MESSAGEPOS"]
        f["MESSAGEBACK"] = vm.savescreen(row, 0, row, vm.maxcol())
        put(vm, row, 0, vm.center(f["MESSAGETEXT"], vm.maxcol() + 1, True), item_color(vm, obj, "MESSAGES"))
    return obj


def prompt_select(vm, obj, *_, selected):
    obj.values["SELECTED"] = selected
    prompt_message(vm, obj, hide=not selected)
    return prompt_display(vm, obj)


def menu_new(vm, obj, row=None, col=None, message_row=None, *_, bar=False):
    f = obj.values
    f.update(OBJECTTYPE="BAR" if bar else "POPUPMENU", ITEMS=[], ACTIVE=1, COLOROBJECT=make(vm, "COLORSET", "DEFAULT"),
             WRAPPABLE=False, BACKGROUND=None, REMEMBER=False)
    if bar:
        f.update(TOP=row or 0, MESSAGEPOS=col, DISTANCE=0, ISOPEN=False)
    else:
        f.update(FIXPOSTOP=row, FIXPOSLEFT=col, MESSAGEPOS=message_row, MAXWIDTH=None, LINES=0, FOLLOWKEY="\x10",
                 ACTIONKEY=" ", HASHEADER=False, HASFOOTER=False, VISIBLE=False, FORMATTED=False, FORMATSTRING="")
    return obj


def popup_label(vm, obj, value=None, *_, field):
    obj.values.update({field: value, "HAS" + field: value is not None, "FORMATTED": False})
    return obj


def popup_add(vm, obj, value=None, *_):
    f = obj.values
    f["ITEMS"].append(value)
    f.update(LINES=len(f["ITEMS"]) + f["HASHEADER"] + f["HASFOOTER"], FORMATTED=False)
    return obj


def caption(obj, item):
    drop = str.maketrans("", "", obj.values["FOLLOWKEY"])
    return item.values["TEXT"].translate(drop).strip(" ")


def menu_calc(vm, obj, *_):
    f = obj.values
    if f["OBJECTTYPE"] == "BAR":
        col = 0
        for item in f["ITEMS"]:
            item.values.update(TOP=f["TOP"], LEFT=col, MESSAGEPOS=f["MESSAGEPOS"])
            col += len(item.values["TEXT"]) + f["DISTANCE"]
    else:
        width = max((len(caption(obj, item)) for item in f["ITEMS"]), default=0)
        cell = vm.find_memvar("LISTMAXWIDTH")
        if cell is not None:
            cell.assign(width + 4)
        lines = 2 + f["HASHEADER"] + f["HASFOOTER"] + len(f["ITEMS"])
        row, col = defaults((f["FIXPOSTOP"], vm.terminal.row), (f["FIXPOSLEFT"], vm.terminal.col))
        row = min(row, vm.maxrow() - lines)
        col = min(col, vm.maxcol() - width - 4)
        f.update(TOP=row, LEFT=col, BOTTOM=row + lines - 1, RIGHT=col + width + 4, MAXWIDTH=width,
                 LINES=lines, FORMATTED=False)
    return obj


def token_case(vm, text, upper):
    result = []
    for index in range(1, len(text) + 2):
        token = vm.invoke("TOKEN", [text, None, index])
        separator = vm.invoke("TOKENSEP", [True])
        if not (token or separator):
            break
        result.append(vm.case_text(token[:1], upper) + vm.case_text(token[1:], not upper) + separator)
    return "".join(result)


def popup_format(vm, obj, fmt=None, *_):
    f = obj.values
    fmt = (f["FORMATSTRING"] or "") if fmt is None else fmt
    f["FORMATSTRING"] = fmt
    menu_calc(vm, obj)
    for i, item in enumerate(f["ITEMS"], 1):
        label = caption(obj, item)
        if "UPPERCASE" in fmt:
            label = vm.case_text(label, True)
        elif "LOWERCASE" in fmt:
            label = vm.case_text(label, False)
        elif "1STUP" in fmt or "1STLOW" in fmt:
            label = token_case(vm, label, "1STUP" in fmt)
        width = f["MAXWIDTH"]
        if "LEFT" in fmt:
            label = label.ljust(width)
        elif "RIGHT" in fmt:
            label = label.rjust(width)
        elif "CENTER" in fmt:
            label = vm.center(label, width, True)
        else:
            label = label.ljust(width)
        suffix = {"O": f["FOLLOWKEY"], "B": f["ACTIONKEY"]}.get(vm.valtype(item.values["CONTENT"]), " ")
        item.values.update(TEXT=" " + label + " " + suffix, TOP=f["TOP"] + int(f["HEADER"] is not None) + i,
                           LEFT=f["LEFT"] + 1, MESSAGEPOS=f["MESSAGEPOS"])
    f["FORMATTED"] = True
    return obj


def popup_bounds(vm, obj):
    f = obj.values
    return clip(vm, (f["TOP"], f["LEFT"], f["BOTTOM"] + 1, f["RIGHT"] + 2))


def menu_display(vm, obj, *_):
    f = obj.values
    bar = f["OBJECTTYPE"] == "BAR"
    if bar:
        menu_calc(vm, obj)
        put(vm, f["TOP"], 0, " " * (vm.maxcol() + 1), item_color(vm, obj, "MENUNSELECTED"))
    else:
        if not f["FORMATTED"]:
            popup_format(vm, obj)
        if f["VISIBLE"]:
            return None
        f.update(BACKGROUND=vm.savescreen(*popup_bounds(vm, obj)), VISIBLE=True)
        bounds = tuple(f[k] for k in ("TOP", "LEFT", "BOTTOM", "RIGHT"))
        panel(vm, bounds, item_color(vm, obj, "BACKGROUND"), item_color(vm, obj, "SHADOW"))
        vm.invoke("KANTE", [f["TOP"] + int(f["HASHEADER"]), f["LEFT"], f["BOTTOM"] - int(f["HASFOOTER"]),
                            f["RIGHT"], item_color(vm, obj, "POPUPBORDER")])
        for key, row in (("HEADER", f["TOP"]), ("FOOTER", f["BOTTOM"])):
            if f["HAS" + key]:
                put(vm, row, f["LEFT"], vm.center(f[key], f["MAXWIDTH"] + 5, True), item_color(vm, obj, key))
    for item in f["ITEMS"]:
        call(vm, item, "DISPLAY")
    return obj if bar else None


def popup_hide(vm, obj, *_):
    restore(vm, popup_bounds(vm, obj), obj.values["BACKGROUND"])
    obj.values["VISIBLE"] = False
    return obj


def bar_activate(vm, obj, index=None, *_):
    f = obj.values
    index = f["ACTIVE"] if index is None else index
    if not 1 <= index <= len(f["ITEMS"]):
        return None
    select(vm, obj, index=index)
    p = current(vm, obj, "ITEMS").values
    if vm.valtype(p["CONTENT"]) == "O":
        row, col = vm.terminal.row, vm.terminal.col
        vm.terminal.cursor(p["TOP"] + 1, p["LEFT"])
        result = vm.invoke("EVALOBJECT", [p["CONTENT"]])
        vm.terminal.cursor(row, col)
        return result


def menu_choose(vm, obj, hold=None, leave=None, *_):
    f = obj.values
    bar = f["OBJECTTYPE"] == "BAR"
    menu_display(vm, obj)
    if not f["ITEMS"]:
        return None
    if not bar and not f["REMEMBER"]:
        call(vm, current(vm, obj, "ITEMS"), "LOLITE")
        f["ACTIVE"] = 1
    call(vm, current(vm, obj, "ITEMS"), "HILITE")
    directions = {4: "NEXT", 19: "PREVIOUS"} if bar else {24: "NEXT", 5: "PREVIOUS"}
    directions.update({3: "LAST", 18: "FIRST"})
    result = None
    while True:
        item = current(vm, obj, "ITEMS")
        content = item.values["CONTENT"]
        if bar and f["ISOPEN"]:
            result = bar_activate(vm, obj)
            key = vm.last_key()
        else:
            key = vm.inkey(0)
        if key in directions:
            select(vm, obj, action=directions[key])
        elif bar and key == 24:
            bar_activate(vm, obj)
        elif key == 13:
            if bar:
                f["ISOPEN"] = True
            kind = vm.valtype(content)
            if kind == "C":
                result = item
                if bar:
                    break
            elif kind == "B":
                vm.eval(content)
            elif not bar and kind == "O":
                result = vm.invoke("EVALOBJECT", [content])
            if not bar and leave:
                break
        elif key == 27:
            if bar and f["ISOPEN"]:
                f["ISOPEN"] = False
            else:
                result = None
                call(vm, item, "HIDEMSG")
                break
        elif not bar and key in (4, 19):
            call(vm, item, "HIDEMSG")
            break
    if not bar and not hold:
        popup_hide(vm, obj)
    return result


def identity(vm, obj, *_):
    return obj


NAVIGATION = {k: partial(select, action=k) for k in ("NEXT", "PREVIOUS", "FIRST", "LAST")}
MENU = {
    "BUTTON": factory("OBJECTTYPE TOP LEFT TEXT ACCELERATOR FOCUSSED PRESSED TEXTFORECOLOR TEXTBACKCOLOR ACCCOLOR "
                      "SHADOWCOLOR BACKCOLOR ACCKEY FOCUSKEYBEGIN FOCUSKEYEND", {
        "NEW": button_new, "DISPLAY": button_display, "SETCOLOR": button_colors, "SETKEYS": button_keys,
        **{name: partial(mark, key=field, value=value, method=button_display) for name, field, value in (
            ("SETFOCUS", "FOCUSSED", True), ("KILLFOCUS", "FOCUSSED", False),
            ("PUSH", "PRESSED", True), ("RELEASE", "PRESSED", False))}}),
    "BUTTONLIST": factory("OBJECTTYPE BUTTON ACTIVE WRAP LEAVEBYACC", {
        "NEW": button_list, "ADDBUTTON": partial(append, field="BUTTON"), "CHOOSE": button_choose, "GOFORACC": go_acc,
        **{"GO" + k: partial(select, action=k, buttons=True) for k in NAVIGATION},
        "HORIZISE": identity, "VERTIZISE": identity}),
    "PROMPT": factory("OBJECTTYPE TOP LEFT TEXT ID MESSAGETEXT MESSAGEPOS MESSAGEBACK MESSAGEISON ACCELERATOR ACCPOSITION "
                      "COLOROBJECT ACCKEY CHECKKEY DISABLED SELECTED CHECKED CONTENT CONTENTRETURN", {
        "NEW": prompt_new, "DISPLAY": prompt_display, "HILITE": partial(prompt_select, selected=True),
        "LOLITE": partial(prompt_select, selected=False), "SHOWMSG": prompt_message, "HIDEMSG": partial(prompt_message, hide=True),
        **{name: partial(mark, key=field, value=value, method=prompt_display) for name, field, value in (
            ("DISABLE", "DISABLED", True), ("ENABLE", "DISABLED", False), ("CHECK", "CHECKED", True), ("UNCHECK", "CHECKED", False))}},
        defaults_by_method={"NEW": (0, 0, " " * 10, lambda vm, obj: make(vm, "COLORSET", "DEFAULT"))}),
    "POPUPMENU": factory("OBJECTTYPE FIXPOSTOP FIXPOSLEFT TOP LEFT BOTTOM RIGHT MESSAGEPOS ITEMS ACTIVE MAXWIDTH LINES "
                         "FOLLOWKEY ACTIONKEY COLOROBJECT HEADER HASHEADER FOOTER HASFOOTER VISIBLE FORMATTED WRAPPABLE "
                         "BACKGROUND FORMATSTRING REMEMBER", {
        **NAVIGATION, "NEW": menu_new, "ADDITEM": popup_add, "DISPLAY": menu_display, "HIDE": popup_hide, "CHOOSE": menu_choose,
        "CALCULATE": menu_calc, "SETFORMAT": popup_format, "SETHEADER": partial(popup_label, field="HEADER"),
        "SETFOOTER": partial(popup_label, field="FOOTER")}, defaults_by_method={"CHOOSE": (False, False)}),
    "BAR": factory("OBJECTTYPE TOP MESSAGEPOS ITEMS DISTANCE ACTIVE COLOROBJECT WRAPPABLE BACKGROUND ISOPEN REMEMBER", {
        **NAVIGATION, "NEW": partial(menu_new, bar=True), "ADDITEM": partial(append, field="ITEMS"), "DISPLAY": menu_display,
        "HIDE": identity, "CALCULATE": menu_calc, "CHOOSE": menu_choose, "ACTIVATE": bar_activate},
        defaults_by_method={"CHOOSE": (True,), "ACTIVATE": (lambda vm, obj: obj.values["ACTIVE"],)}),
}
