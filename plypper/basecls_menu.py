"""Menus and prompts from the BASECLS SuperClass extension."""

from functools import partial

from .numeric import NUMERIC_TYPES
from .oop_system import argument
from .superclass import SuperObject
from .terminal import ALT_LETTER_SCANS, KEY_CODES, color_attribute
from .tool_screen import display_box


DOUBLE_FRAME = "╔═╗║╝═╚║"


def menu_constructor(vm, *args, name, method):
    from .basecls import create

    return vm.get_member(create(vm, name=name), method, args)


def default_block(value):
    from .runtime import Block

    return Block([], [["CONST", value], ["RETURN"]], {})


def colors_init(vm, obj, *_):
    normal, selected, *_ = vm.terminal.set_color().split(",")
    obj.values.update(COLORSPEC=f"{normal},{selected},{selected}",
                      PROMPTCOLOR=[1, 3], HILITECOLOR=[2, 3], KEYCOLOR=[1, 3])
    return obj


def menu_base_init(vm, obj, *_):
    colors_init(vm, obj)
    obj.values.update(CURRENT=0, WRAP=False, PROMPTS=[], IMAGE=None, BACKSCREEN=None, MAXLEN=0)
    return obj


def menu_base_add(vm, obj, prompt=None, *_):
    prompt = argument(prompt)
    slots = obj.values
    prompts = slots["PROMPTS"]
    vm.member_reference(prompt, "PARENT", None).assign(obj)
    vm.member_reference(prompt, "ARRAYPOSITION", None).assign(len(prompts) + 1)
    prompts.append(prompt)
    if vm.get_member(prompt, "ISPROMPT", []):
        text = vm.get_member(prompt, "PROMPT")
        if not isinstance(text, str):
            vm.signal_error("LEN", 1111, [text])
        else:
            slots["MAXLEN"] = max(slots["MAXLEN"], len(text))
    return obj


def upper_to_alt(vm, key=None, *_):
    key = argument(key)
    if not isinstance(key, str):
        key = vm.signal_error("UPPER", 1102, [key])
        if not isinstance(key, str):
            return 0
    scan = ALT_LETTER_SCANS.get(key.lower())
    return scan + 256 if scan is not None else 0


def bar_prompt_init(vm, obj, column=None, text=None, key=None, *_):
    colors_init(vm, obj)
    obj.values.update(COLUMN=argument(column), PROMPT=argument(text), KEY=argument(key),
                      SELECTBLOCK=default_block(True), ACTION=default_block(None))
    return obj


def box_prompt_init(vm, obj, text=None, key=None, select=None, quick=None, *_):
    colors_init(vm, obj)
    obj.values.update(PROMPT=argument(text), KEY=argument(key), QUICKKEY=argument(quick),
                      SELECTBLOCK=argument(select, default_block(True)), ACTION=default_block(None))
    return obj


def set_action(vm, obj, action=None, *_):
    action = argument(action)
    obj.values["ACTION"] = action
    if isinstance(action, SuperObject) and "PARENT" in action.values:
        vm.member_reference(action, "PARENT", None).assign(obj)


def line_init(vm, obj, frame=None, *_):
    obj.values["FRAME"] = argument(frame)
    return obj


def old_prompt_position(vm, obj, *_):
    slots = obj.values
    parent = slots["PARENT"].values
    if "LINENUMBER" in parent:
        return [parent["LINENUMBER"], slots["COLUMN"]]
    return [parent["TOP"] + slots["ARRAYPOSITION"], parent["LEFT"] + 1]


def old_palette(slots, field, fallback):
    indices = slots[field]
    colors = slots["COLORSPEC"].split(",")
    return [colors[index - 1] if 0 < index <= len(colors) else fallback for index in indices]


def old_prompt_display(vm, obj, *_, selected=False):
    slots = obj.values
    row, col = old_prompt_position(vm, obj)
    text = slots["PROMPT"]
    key = slots["KEY"]
    if not isinstance(key, str):
        vm.signal_error("AT", 1108, [key, text])
        return
    parent = slots["PARENT"].values
    color, accent = old_palette(slots, "HILITECOLOR" if selected else "PROMPTCOLOR", "W/N")
    if selected and "LINENUMBER" not in parent:
        text = text[:parent["MAXLEN"]].ljust(parent["MAXLEN"])
        color = accent
    vm.terminal.write(row, col, text, color_attribute(color))


def line_display(vm, obj, *_):
    row, col = old_prompt_position(vm, obj)
    width = obj.values["PARENT"].values["MAXLEN"]
    frame = obj.values["FRAME"]
    if isinstance(frame, str) and frame:
        text = frame[:1] + frame[1:2] * width + frame[-1:]
        vm.terminal.write(row, col - 1, text)


def menu_base_display(vm, obj, *_):
    for prompt in obj.values["PROMPTS"]:
        vm.get_member(prompt, "DEHILITE", [])


def menu_quick_prompt(vm, obj, key):
    if isinstance(key, str):
        key = key.upper()
    for prompt in obj.values["PROMPTS"]:
        if not vm.get_member(prompt, "ISPROMPT", []):
            continue
        slots = prompt.values
        quick_key = slots["QUICKKEY"]
        if isinstance(quick_key, str):
            quick_key = quick_key.upper()
        if vm.apply_binary("COMPARE", key, quick_key) and slots["STATUS"] is not False:
            return prompt
    return None


def menu_base_check_key(vm, obj, key=None, *_):
    prompt = menu_quick_prompt(vm, obj, argument(key))
    return prompt.values["ACTION"] if prompt is not None else None


def bar_shortcut(vm, obj, key):
    for index, prompt in enumerate(obj.values["PROMPTS"], 1):
        slots = prompt.values
        if isinstance(slots["KEY"], str) and slots["STATUS"] is not False:
            if key == upper_to_alt(vm, slots["KEY"]):
                return index
    return 0


def bar_init(vm, obj, row=None, *_):
    menu_base_init(vm, obj)
    obj.values.update(BARCOLOR=1, LINENUMBER=argument(row), CONTROLLER=None,
                      LEVEL=0, CLICKSPEED=5, ACTIVE=False)
    return obj


def box_init(vm, obj, top=None, left=None, bottom=None, right=None, frame=None, *_):
    menu_base_init(vm, obj)
    top, left, bottom, right = map(argument, (top, left, bottom, right))
    obj.values.update(TOP=top, LEFT=left, BOTTOM=bottom, RIGHT=right, BOXCOLOR=1,
                      FRAME=argument(frame, DOUBLE_FRAME + " "), PARENT=None)
    obj.values["MAXLEN"] = vm.apply_binary("SUBTRACT", vm.apply_binary("SUBTRACT", right, left), 1)
    return obj


def box_add_line(vm, obj, frame=None, *_):
    line = menu_constructor(vm, frame, name="MENULINE", method="INIT")
    menu_base_add(vm, obj, line)


def old_menu_rectangle(vm, slots):
    if "LINENUMBER" in slots:
        return slots["LINENUMBER"], 0, slots["LINENUMBER"], vm.terminal.column_count - 1
    return tuple(slots[field] for field in ("TOP", "LEFT", "BOTTOM", "RIGHT"))


def old_menu_show(vm, obj, *_):
    slots = obj.values
    for prompt in slots["PROMPTS"]:
        if vm.get_member(prompt, "ISPROMPT", []):
            previous = prompt.values["STATUS"]
            status = vm.eval(prompt.values["SELECTBLOCK"])
            if vm.apply_binary("NOT_EQUAL", previous, status):
                prompt.values["STATUS"] = status
    rect = old_menu_rectangle(vm, slots)
    slots["BACKSCREEN"] = vm.terminal.save(*rect)
    if "FRAME" in slots:
        colors = slots["COLORSPEC"].split(",")
        display_box(vm.terminal, *rect, slots["FRAME"], colors[slots["BOXCOLOR"] - 1])
        menu_base_display(vm, obj)
        old_menu_nav(vm, obj, step=1, edge=True)
        box_current_display(vm, obj, selected=True)
        return
    menu_base_display(vm, obj)


def old_menu_hide(vm, obj, *_):
    slots = obj.values
    snapshot = slots["BACKSCREEN"]
    if snapshot is not None:
        vm.terminal.restore_screen(*old_menu_rectangle(vm, slots), snapshot)


def old_menu_deactivate(vm, obj, *_):
    obj.values["ACTIVE"] = False
    return False


def old_menu_nav(vm, obj, *_, step, edge=False):
    slots = obj.values
    prompts = slots["PROMPTS"]
    current = slots["CURRENT"] or 0
    positions = [i for i, prompt in enumerate(prompts, 1) if vm.get_member(prompt, "ISPROMPT", [])]
    if step < 0:
        positions.reverse()
    if not positions:
        return
    if edge:
        target = positions[0]
    else:
        fallback = positions[0] if slots["WRAP"] else current
        target = next((index for index in positions if (index - current) * step > 0), fallback)
    slots["CURRENT"] = target


def box_current_display(vm, obj, *_, selected=False):
    slots = obj.values
    if 1 <= slots["CURRENT"] <= len(slots["PROMPTS"]):
        old_prompt_display(vm, slots["PROMPTS"][slots["CURRENT"] - 1], selected=selected)


BOX_NAVIGATION = {
    KEY_CODES["up"]: (-1, False), KEY_CODES["down"]: (1, False),
    KEY_CODES["home"]: (1, True), KEY_CODES["end"]: (-1, True),
}


def box_select_prompt(vm, menu, key):
    slots = menu.values
    if key in BOX_NAVIGATION:
        step, edge = BOX_NAVIGATION[key]
        box_current_display(vm, menu)
        old_menu_nav(vm, menu, step=step, edge=edge)
        box_current_display(vm, menu, selected=True)
        return None
    if key == KEY_CODES["enter"] and 1 <= slots["CURRENT"] <= len(slots["PROMPTS"]):
        prompt = slots["PROMPTS"][slots["CURRENT"] - 1]
        if vm.get_member(prompt, "ISPROMPT", []) and vm.eval(prompt.values["SELECTBLOCK"]) is True:
            return prompt
    elif 32 <= key <= 255:
        prompt = menu_quick_prompt(vm, menu, vm.chr(key))
        if prompt is not None:
            slots["CURRENT"] = prompt.values["ARRAYPOSITION"]
            return prompt
    return None


def close_menu_box(vm, bar, boxes):
    prompt, menu = boxes.pop()
    vm.get_member(menu, "VANISH", [])
    vm.get_member(prompt, "DEHILITE", [])
    bar.values.update(LEVEL=len(boxes), CONTROLLER=boxes[-1][1] if boxes else None)


def bar_execute(vm, obj, *_):
    slots = obj.values
    if not slots["ACTIVE"]:
        old_menu_show(vm, obj)
    slots["ACTIVE"] = True
    vm.terminal.keyboard("")
    boxes = []
    try:
        while slots["ACTIVE"]:
            key = vm.inkey(0)
            if key == KEY_CODES["esc"]:
                if boxes:
                    close_menu_box(vm, obj, boxes)
                    continue
                old_menu_deactivate(vm, obj)
                return default_block(None)
            switching = key in (KEY_CODES["left"], KEY_CODES["right"])
            if switching:
                previous = slots["CURRENT"]
                old_menu_nav(vm, obj, step=1 if key == KEY_CODES["right"] else -1)
                if not boxes or slots["CURRENT"] == previous:
                    continue
                while boxes:
                    close_menu_box(vm, obj, boxes)
            if boxes:
                prompt = box_select_prompt(vm, boxes[-1][1], key)
                if prompt is None:
                    continue
            else:
                index = slots["CURRENT"] if switching or key == KEY_CODES["enter"] else bar_shortcut(vm, obj, key)
                if index is None or not 1 <= index <= len(slots["PROMPTS"]):
                    continue
                prompt = slots["PROMPTS"][index - 1]

            action = prompt.values["ACTION"]
            if isinstance(action, SuperObject) and "BOXCOLOR" in action.values:
                if not boxes:
                    slots["CURRENT"] = prompt.values["ARRAYPOSITION"]
                vm.get_member(prompt, "HILITE", [])
                boxes.append((prompt, action))
                slots.update(CONTROLLER=action, LEVEL=len(boxes))
                vm.get_member(action, "APPEAR", [])
                continue
            if switching:
                continue
            if boxes:
                slots["CURRENT"] = None
            return action
        return default_block(None)
    finally:
        while boxes:
            close_menu_box(vm, obj, boxes)


def bar_auto_execute(vm, obj, *_):
    while True:
        action = bar_execute(vm, obj)
        if not obj.values["ACTIVE"]:
            return
        vm.eval(action)


def positional_menu_init(vm, obj, name=None, *_):
    normal, selected, *_ = vm.terminal.set_color().split(",")
    obj.values.update(MENUNAME=argument(name), CURRENT=0, PROMPTS=[],
                      HICOLOR=selected, UNHICOLOR=normal, LOCOLOR=normal, UNLOCOLOR=selected,
                      KEYCOLOR=selected, MESSAGECOLOR=normal, MESSAGELINE=0, MESSAGECENTER=False)
    if "WRAP" in obj.values:
        obj.values["WRAP"] = False
    return obj


def popup_init(vm, obj, top=None, left=None, bottom=None, right=None, frame=None, *_):
    positional_menu_init(vm, obj)
    obj.values.update(TOP=argument(top), LEFT=argument(left), BOTTOM=argument(bottom), RIGHT=argument(right),
                      FRAME=DOUBLE_FRAME, ROWPOS=None)
    return obj


def positional_prompt_init(vm, obj, row=None, col=None, text=None, message=None, key=None, available=None, *_):
    text = argument(text)
    if key is None:
        key = text[:1] if isinstance(text, str) else vm.signal_error("LEFT", 1124, [text, 1])
    obj.values.update(ROW=argument(row), COL=argument(col), PROMPT=text, MESSAGE=argument(message, ""),
                      KEY=argument(key), AVAILBLOCK=argument(available, default_block(True)))
    return obj


def popup_prompt_init(vm, obj, text=None, message=None, action=None, key=None, available=None, *_):
    positional_prompt_init(vm, obj, None, None, text, message, key, available)
    obj.values["ACTIONBLOCK"] = argument(action, default_block(None))
    return obj


def positional_add(vm, obj, prompt=None, *_):
    slots = obj.values
    prompt = argument(prompt)
    for field, source in (
        ("HICOLOR", "HICOLOR"), ("UNHICOLOR", "UNLOCOLOR"), ("LOCOLOR", "LOCOLOR"),
        ("UNLOCOLOR", "UNHICOLOR"), ("KEYCOLOR", "KEYCOLOR"),
    ):
        vm.member_reference(prompt, field, None).assign(slots[source])
    slots["PROMPTS"].append(prompt)


def positional_get_block(vm, obj, index=None, *_):
    prompts = obj.values["PROMPTS"]
    index = argument(index)
    if type(index) in NUMERIC_TYPES and 1 <= int(index) <= len(prompts):
        prompt = prompts[int(index) - 1].values
        if vm.eval(prompt["AVAILBLOCK"]) is True:
            return prompt["ACTIONBLOCK"]
    return None


def positional_draw(vm, obj, *_, selected=False):
    slots = obj.values
    color = slots["HICOLOR"] if selected else slots["LOCOLOR"]
    vm.terminal.write(slots["ROW"], slots["COL"], slots["PROMPT"], color_attribute(color or "W/N"))


def menu_to_step(vm, obj, *_, step):
    slots = obj.values
    current = slots["CURRENT"]
    prompts = slots["PROMPTS"]
    previous = vm.array_get(prompts, current)
    target = current + step
    if slots["WRAP"]:
        target = (target - 1) % len(prompts) + 1
    if 1 <= target <= len(prompts):
        positional_draw(vm, previous)
        slots["CURRENT"] = target
        positional_draw(vm, prompts[target - 1], selected=True)
        positional_message(vm, obj)


def positional_message(vm, obj, *_):
    slots = obj.values
    row = slots["MESSAGELINE"]
    current = slots["CURRENT"]
    if row <= 0 or not 1 <= current <= len(slots["PROMPTS"]):
        return
    text = slots["PROMPTS"][current - 1].values["MESSAGE"]
    width = vm.terminal.column_count
    text = text[:width]
    text = text.center(width) if slots["MESSAGECENTER"] else text.ljust(width)
    vm.terminal.write(row, 0, text, color_attribute(slots["MESSAGECOLOR"]))


def positional_execute(vm, obj, *_):
    slots = obj.values
    terminal = vm.terminal
    prompts = slots["PROMPTS"]
    popup = "ROWPOS" in slots
    pre, post = slots["PREBLOCK"], slots["POSTBLOCK"]
    if pre is not None:
        vm.eval(pre)
    available = [i for i, prompt in enumerate(prompts, 1) if vm.eval(prompt.values["AVAILBLOCK"]) is True]
    if popup:
        for i, prompt in enumerate(prompts, 1):
            prompt.values["STATUS"] = i in available
    keys = {}
    for i, prompt in enumerate(prompts, 1):
        key = prompt.values["KEY"]
        if not isinstance(key, str):
            key = vm.signal_error("UPPER", 1102, [key])
        if i in available and key:
            keys.setdefault(key.upper(), i)
    rect = tuple(slots[k] for k in ("TOP", "LEFT", "BOTTOM", "RIGHT")) if popup else None
    if popup:
        for coord in rect:
            if type(coord) not in NUMERIC_TYPES:
                return vm.signal_error("-", 1082, [rect[2], rect[0]])
    snapshot = terminal.save(*rect) if popup else None
    old_cursor = terminal.row, terminal.col, terminal.cursor_style
    if not available:
        if post is not None:
            vm.eval(post)
        return 0
    cursor = available.index(slots["CURRENT"]) if slots["CURRENT"] in available else 0
    result = 0
    try:
        terminal.set_cursor_style(0)
        while True:
            slots["CURRENT"] = current = available[cursor]
            if popup:
                draw_popup(vm, obj)
            else:
                for i, prompt in enumerate(prompts, 1):
                    positional_draw(vm, prompt, selected=i == current)
            positional_message(vm, obj)
            key = vm.inkey(0)
            if key == KEY_CODES["enter"]:
                result = current
                break
            if key == KEY_CODES["esc"]:
                slots["CURRENT"] = 0
                break
            if key in (KEY_CODES["up"], KEY_CODES["down"]):
                target = cursor + (1 if key == KEY_CODES["down"] else -1)
                cursor = target % len(available) if slots.get("WRAP") else min(len(available) - 1, max(0, target))
            elif popup and key in (KEY_CODES["home"], KEY_CODES["end"], KEY_CODES["pageup"], KEY_CODES["pagedown"]):
                jump = max(1, slots["BOTTOM"] - slots["TOP"] - 1)
                target = {1: 0, 6: len(available) - 1, 18: cursor - jump, 3: cursor + jump}[key]
                cursor = min(len(available) - 1, max(0, target))
            elif 32 <= key <= 255 and (match := keys.get(vm.chr(key).upper())) is not None:
                if not popup:
                    slots["CURRENT"] = result = match
                    positional_draw(vm, prompts[match - 1], selected=True)
                    break
                cursor = available.index(match)
    finally:
        if popup:
            terminal.restore_screen(*rect, snapshot)
        terminal.cursor(*old_cursor[:2])
        terminal.set_cursor_style(old_cursor[2])
    if post is not None:
        vm.eval(post)
    return result


def draw_popup(vm, obj):
    slots = obj.values
    top, left, bottom, right = (slots[k] for k in ("TOP", "LEFT", "BOTTOM", "RIGHT"))
    display_box(vm.terminal, top, left, bottom, right, slots["FRAME"] + " ", slots["LOCOLOR"])
    height = max(0, bottom - top - 1)
    start = max(0, slots["CURRENT"] - height)
    slots["ROWPOS"] = top + slots["CURRENT"] - start - 1
    for row, prompt in enumerate(slots["PROMPTS"][start:start + height], top + 1):
        values = prompt.values
        values.update(ROW=row, COL=left + 1)
        color = values["HICOLOR"] if row - top + start == slots["CURRENT"] else values["LOCOLOR"]
        vm.terminal.write(row, left + 1, values["PROMPT"][:max(0, right - left - 1)], color_attribute(color))


def fields(*names):
    return dict.fromkeys(names, "E")


COLORS = fields("COLORSPEC", "PROMPTCOLOR", "HILITECOLOR", "KEYCOLOR")
MENU_BASE = {**COLORS, **fields("CURRENT", "WRAP", "PROMPTS", "IMAGE", "BACKSCREEN", "MAXLEN")}
MENU_BASE_METHODS = {"INIT": menu_base_init, "ADDPROMPT": menu_base_add,
                     "CHECKKEY": menu_base_check_key, "DISPLAYPROMPTS": menu_base_display}
POSITIONAL = fields("CURRENT", "PREBLOCK", "POSTBLOCK", "HICOLOR", "UNHICOLOR", "LOCOLOR",
                    "UNLOCOLOR", "KEYCOLOR", "PROMPTS")
MESSAGE = fields("MESSAGELINE", "MESSAGECENTER", "MESSAGECOLOR")
POSITIONAL_METHODS = {"ADDPROMPT": positional_add, "GETBLOCK": positional_get_block,
                      "EXECUTE": positional_execute}
MENU_CLASSES = {
    "COLORSPEC": (COLORS, {"INIT": colors_init}),
    "MENUBASE": (MENU_BASE, MENU_BASE_METHODS),
    "PROMPT": ({**COLORS, **fields("COLUMN", "PROMPT", "SELECTBLOCK", "STATUS", "KEY", "QUICKKEY",
                                  "PARENT", "ARRAYPOSITION", "ACTION")}, {
        "INIT": box_prompt_init, "BARINIT": bar_prompt_init, "GETPOSITION": old_prompt_position,
        "ISPROMPT": lambda vm, obj, *_: True, "SETACTION": set_action,
        "HILITE": partial(old_prompt_display, selected=True), "DEHILITE": old_prompt_display,
    }),
    "MENULINE": (fields("FRAME", "PARENT", "ARRAYPOSITION"), {
        "INIT": line_init, "ISPROMPT": lambda vm, obj, *_: False,
        "GETPOSITION": old_prompt_position, "DEHILITE": line_display,
    }),
    "BARMENU": ({**MENU_BASE, **fields("BARCOLOR", "LINENUMBER", "CONTROLLER", "LEVEL", "CLICKSPEED",
                                     "ACTIVE"), "ACTIVE": "P"}, {
        **MENU_BASE_METHODS, "INIT": bar_init, "APPEAR": old_menu_show, "VANISH": old_menu_hide,
        "EXECUTE": bar_execute, "AUTOEXECUTE": bar_auto_execute,
        "DEACTIVATE": old_menu_deactivate, "NEXT": partial(old_menu_nav, step=1),
        "PREVIOUS": partial(old_menu_nav, step=-1),
    }),
    "BOXMENU": ({**MENU_BASE, **fields("TOP", "LEFT", "BOTTOM", "RIGHT", "BOXCOLOR", "FRAME", "PARENT")}, {
        **MENU_BASE_METHODS, "INIT": box_init, "ADDLINE": box_add_line,
        "APPEAR": old_menu_show, "VANISH": old_menu_hide,
        "HILITE": partial(box_current_display, selected=True), "DEHILITE": box_current_display,
        "NEXT": partial(old_menu_nav, step=1), "PREVIOUS": partial(old_menu_nav, step=-1),
        "HOME": partial(old_menu_nav, step=1, edge=True), "END": partial(old_menu_nav, step=-1, edge=True),
    }),
    "MENUTO": ({**fields("MENUNAME", "CURRENT", "HICOLOR", "UNHICOLOR", "LOCOLOR", "UNLOCOLOR", "KEYCOLOR",
                        "PREBLOCK", "POSTBLOCK"), **MESSAGE, **fields("WRAP", "PROMPTS")}, {
        **POSITIONAL_METHODS, "INIT": positional_menu_init, "DISPLAYMESSAGE": positional_message,
        "UP": partial(menu_to_step, step=-1), "DOWN": partial(menu_to_step, step=1),
    }),
    "POPMENU": ({**fields("MENUNAME", "TOP", "LEFT", "BOTTOM", "RIGHT"), **POSITIONAL,
                 **fields("FRAME"), **MESSAGE, **fields("ROWPOS")}, {
        **POSITIONAL_METHODS, "INIT": popup_init, "DISPLAYMESAGE": positional_message,
    }),
    "MENUPROMPT": (fields("ROW", "COL", "PROMPT", "MESSAGE", "AVAILBLOCK", "KEY", "HICOLOR", "UNHICOLOR",
                          "LOCOLOR", "UNLOCOLOR", "KEYCOLOR", "ACTIONBLOCK", "STATUS"), {
        "MENU2INIT": positional_prompt_init, "POPINIT": popup_prompt_init,
        "HILITE": partial(positional_draw, selected=True), "DEHILITE": positional_draw,
    }),
}
MENU_FACTORIES = {
    export: partial(menu_constructor, name=name, method=method)
    for export, name, method in (
        ("MENUBARNEW", "BARMENU", "INIT"), ("MENUBOXNEW", "BOXMENU", "INIT"),
        ("BARPROMPTN", "PROMPT", "BARINIT"), ("BOXPROMPTN", "PROMPT", "INIT"),
        ("MENULINENE", "MENULINE", "INIT"), ("MENUTONEW", "MENUTO", "INIT"),
        ("POPMENUNEW", "POPMENU", "INIT"), ("MENUTOPROM", "MENUPROMPT", "MENU2INIT"),
        ("POPPROMPTN", "MENUPROMPT", "POPINIT"),
    )
}
MENU_FACTORIES["UPPER2ALT"] = upper_to_alt

MENU_PARENTS = {"MENUBASE": "COLORSPEC", "PROMPT": "COLORSPEC",
                "BARMENU": "MENUBASE", "BOXMENU": "MENUBASE"}
MENU_PROTECTED = {
    "PROMPT": {"GETPOSITION"},
    "MENULINE": {"GETPOSITION"},
    "BARMENU": {"NEXT", "PREVIOUS"},
    "BOXMENU": {"NEXT", "PREVIOUS", "HOME", "END"},
    "MENUTO": {"UP", "DOWN"},
}
