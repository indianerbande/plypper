"""Procedural text menus and dialogs in the RCOOP PROCS module."""

from . import tpc
from .choice import achoice
from .classy import ClassInstance
from .oop import SINGLE_FRAME
from .oop_input import GET_VALUE
from .oop_system import argument, token
from .tool_screen import color_window, display_box


def assign_reference(ref, value):
    if hasattr(ref, "assign"):
        ref.assign(value)
    return value


def menu_color(vm, spec=None, *_):
    source = argument(spec)
    base = token(vm, source, ",", 1)
    inverse = (token(vm, base, "/", 2) + "/" + token(vm, base, "/", 1)).replace("+", " ")
    value = ",".join((base, inverse, token(vm, source, ",", 3), token(vm, source, ",", 4), base))
    return assign_reference(spec, value)


def shadow_box(vm, top, left, bottom, right, frame=None):
    top, left, bottom, right = map(argument, (top, left, bottom, right))
    frame = argument(frame, SINGLE_FRAME + " ")
    screen = vm.terminal
    color_window(screen, top + 1, left + 2, bottom + 1, right + 2, "N+/N")
    display_box(screen, top, left, bottom, right, frame)
    screen.cursor(int(top) + 1, int(left) + 1)
    bg = vm.invoke("TOKEN", [vm.terminal.set_color(), "/,", 2]).strip()
    light, dark = bg + "+/" + bg, "N/" + bg
    color_window(screen, top, left, top, right, light)
    color_window(screen, top, right, bottom, right, dark)
    color_window(screen, bottom, left, bottom, right, dark)
    color_window(screen, top, left, bottom, left, light)


# Clipper passes these source lines to SET KEY blocks in the installed libraries.
DIALOG_LINES = {
    "rcoop": {"POPUP": 103, "POPUP2": 204, "JANEIN": 162, "NACHFRAGE": 392, "TASTE": 256, "EINGABE": 95},
    "reicom": {"POPUP": 128, "POPUP2": 229, "JANEIN": 182, "NACHFRAGE": 412, "TASTE": 276, "EINGABE": 115},
}


def dialog_site(vm, name):
    return name, DIALOG_LINES["reicom" if vm.library_profile in ("dioclip5", "diolib52", "dio4cl52", "dio4cl53") else vm.library_profile][name]


def select_popup(vm, items, row, col, restore, title, initial, *, animation=None, upwards=False):
    screen = vm.terminal
    old = screen.set_color()
    labels = tpc.menu_items(items)
    title_text = argument(title, "")
    width = max(len(title_text), *map(len, labels))
    enabled = [item != " " for item in labels]
    top, left = argument(row, 0), argument(col, 0)
    assign_reference(row, top + 1)
    assign_reference(col, left + 2)
    top, left = int(top), int(left)
    bottom, right = top + 2 + len(labels), left + width + 7

    def handle_bound_key(code, selected_row, selected_col):
        binding = vm.key_bindings.get(code)
        if binding is None:
            return False
        screen.cursor(selected_row, selected_col)
        caller = "POPUP" if animation is None else "POPUP2"
        vm.eval(binding, *dialog_site(vm, caller), "")
        return True

    snapshot = tpc.snapshot(screen, top, left, bottom + 2, right + 2)
    try:
        if animation is None:
            vm.invoke("SHADOWBOX", [top if title_text else top + 1, left, bottom, right])
        else:
            rows = range(bottom + 1, top - 1, -1) if upwards else range(top, bottom + 2)
            for y in rows:
                vm.invoke("COLORWIN", [y, left, y, right, animation])
                vm.tools_millisec(25)
        entries = []
        for n, label in enumerate(labels):
            if animation is None and not enabled[n]:
                entries.append("─" * (width + 4))
                screen.write(top + n + 2, left, "├" + "─" * (width + 6) + "┤")
            else:
                entries.append(("  " + label).ljust(width + 4))
        if animation is None:
            screen.set_color(vm.invoke("MENUCOLOR", [old]))
        if title_text:
            heading = assign_reference(title, vm.center(title_text, width + 8, True))
            screen.write(top, left, heading, screen.enhanced)
        start = initial
        while True:
            screen.keyboard("")
            result = achoice(screen, vm.evaluate_macro, vm.invoke, top + 2, left + 2, bottom, left + width + 5,
                             entries, enabled, None, start, handle_bound_key=handle_bound_key)
            if animation is not None or result or screen.last_key == 27 or not any(enabled):
                return result
            start = len(entries) if screen.last_key == 4 else 1
    finally:
        if animation is None:
            screen.set_color(old)
        if restore:
            screen.restore_screen(*snapshot.bounds, snapshot.cells)


def popup(vm, items=None, row=None, col=None, restore=None, title=None, initial=None):
    return select_popup(vm, argument(items, "ENDE"), row, col, argument(restore, True), title, argument(initial, 1))


def popup2(vm, items=None, row=None, col=None, direction=None, colors=None, restore=None, initial=None):
    spec = argument(colors, "N+/N")
    color = assign_reference(colors, spec[:spec.find("/") + 2])
    return select_popup(vm, argument(items, "Ende"), row, col, argument(restore, True), "", argument(initial, 1),
                        animation=color, upwards=bool(argument(direction, 0)))


def ask(vm, title=None, message=None, choices=None, initial=None, colors=None):
    screen = vm.terminal
    title = argument(title, "")
    lines = tpc.menu_items(argument(message, "Bitte bestätigen Sie mit Return!"))
    choices = argument(choices, ["OK"])
    initial = argument(initial, 1)
    palette = argument(colors, tpc.dialog_colors(vm))
    span = sum(len(item) + 2 for item in choices)
    width = max(len(title), span, *map(len, lines)) + 4
    height = len(lines) + 7
    top = (screen.row_count - 1 - height) // 2
    left = (screen.column_count - 1 - width) // 2
    pos = (screen.column_count - 1 - span) // 2 + 1
    saved = tpc.snapshot(screen, top, left, top + height + 3, left + width + 3)
    try:
        screen.set_color(palette)
        vm.invoke("SHADOWBOX", [top, left, top + height, left + width])
        screen.write(top + 2, left + 2, vm.center(title, width - 4))
        for row, text in enumerate(lines, top + 4):
            screen.write(row, left + 2, text)
        for item in choices:
            vm.form.prompt(top + height - 2, pos, item)
            pos += len(item) + 2
        selected = vm.form.menu(initial, end_at_prompt=True,
                                binding_arguments=(*dialog_site(vm, "NACHFRAGE"), "NAUSWAHL"))
        cursor = screen.row, screen.col
    finally:
        saved.restore()
    screen.cursor(*cursor)
    return choices[selected - 1].strip(" ") if selected else "OA"


def check_printer(vm, port=None):
    from .runtime import Cell

    # CHECKPRN declares PRIVATE Status before it calls the application-visible driver.
    slot = Cell()
    vm.private.append({"STATUS": slot})
    try:
        status = slot.assign(vm.invoke("PRINTSTAT", [argument(port, 1)]))
        for bit, message in ((1, "Timeout-Fehler des Druckers ..."), (4, "Übertragungsfehler beim Drucken ..."),
                             (6, "Bitte füllen Sie das Papier im Drucker auf ...")):
            if status & (1 << (bit - 1)):
                vm.invoke("WAITFORKEY", [message])
                break
    finally:
        vm.private.pop()


def flag(vm, message=None, row=None, col=None, erase=False, seconds=0):
    screen = vm.terminal
    message = argument(message, " " * 10)
    top, left = int(argument(row, 0)), int(argument(col, 0))
    erase = argument(erase, False)
    seconds = argument(seconds, 0)
    bottom, right = top + 4, left + len(message) + 6
    cursor = screen.row, screen.col
    saved = tpc.snapshot(screen, top, left, bottom + 2, right + 2) if erase else None
    vm.invoke("SHADOWBOX", [top, left, bottom, right])
    screen.write(top + 2, left + 3, message)
    vm.tools_millisec((seconds or 0) * 1000)
    if saved is not None:
        saved.restore()
    screen.cursor(*cursor)


def menu_mask(vm, title=None, filler=None):
    # The standard DOS text driver clears the underlying screen with spaces.
    title = argument(title, "")
    filler = argument(filler, "░")
    tpc.menu_mask(vm, title, filler if vm.terminal.active_window else " ")


def yes_no(vm, title=None, message=None, default=None, colors=None):
    heading = argument(title, "")
    if heading:
        assign_reference(title, " " + heading + " ")
    return tpc.yes_no(vm, heading, argument(message, ""), argument(default, "JA"),
                      argument(colors, tpc.dialog_colors(vm)), shadow_color="N+/N",
                      binding_arguments=(*dialog_site(vm, "JANEIN"), "MENUANSWER"))


def taste(vm):
    console = vm.console_output
    try:
        vm.console_output = False
        vm.wait_for_key("", binding_site=dialog_site(vm, "TASTE"))
    finally:
        vm.console_output = console


def wait_for_key(vm, message=None, colors=None, position=None):
    screen = vm.terminal
    message = argument(message, "Drücken Sie eine Taste")
    spec = vm.invoke("COLORDEF", [])
    colors = argument(colors, spec[9:13] + "," + spec[:4] + spec[-27:])
    row = int(argument(position, 12))
    col = int((screen.column_count - 1 - len(message)) / 2)
    top, left, bottom, right = row - 2, col - 4, row + 2, col + len(message) + 4
    saved = tpc.snapshot(screen, top, left, bottom + 1, right + 2)
    try:
        screen.set_color(colors)
        color_window(screen, top + 1, left + 2, bottom + 1, right + 2, "N+/N")
        color_window(screen, top, left, bottom, right, "R+/R")
        screen.write(row, col, message)
        screen.set_cursor_style(0)
        vm.invoke("TASTE", [])
        return True
    finally:
        saved.restore()


def entry(vm, title=None, message=None, initial=None, width=None, picture=None, colors=None):
    from .runtime import Block

    screen = vm.terminal
    vm.form.scoreboard = False
    width = int(argument(width, 40))
    title, message = argument(title, ""), argument(message, "")
    initial, mask = argument(initial, " " * width), argument(picture, "X" * width)
    spec = vm.invoke("COLORDEF", [])
    argument(colors, spec[9:17] + "," + spec[:8] + spec[-15:])
    outer_width = max(len(message), width) + 6
    left = int((screen.column_count - 1 - outer_width) / 2)
    right = left + outer_width
    saved = tpc.snapshot(screen, 9, left, 17, right + 2)
    vm.private.append({})
    try:
        vm.invoke("SHADOWBOX", [9, left, 15, right])
        screen.write(10, left + 2, title or "")
        screen.write(12, left + 3, message)
        cell = vm.ensure_memvar("STRING")
        cell.assign(initial)
        block = Block(["UPDATED"], GET_VALUE, {"VALUE": cell})
        definition = vm.native_classes["GET"]
        slots = screen.set_color().split(",")
        field_colors = ",".join(slots[index] for index in (4, 1, 0, 3))
        field = vm.initialize_native(ClassInstance(definition), definition,
                                     [13, left + 3, block, cell.value, mask, field_colors])
        field.native.binding_arguments = (*dialog_site(vm, "EINGABE"), vm.case_text(field.native.name, True))
        vm.set_memvar("INPUTOBJ", field)
        screen.set_cursor_style(1)
        vm.invoke("READMODAL", [[field]])
        cell.assign(cell.value.strip(" "))
        return cell.value
    finally:
        vm.private.pop()
        saved.restore()
        screen.set_cursor_style(0)


def for_update(vm):
    caller = vm.current_routine.rsplit(":", 1)[-1][:10]
    vm.invoke("WAITFORKEY", [f"Funktion {caller}() noch nicht implementiert ..."])


def show_error(vm, top=None, left=None, bottom=None, right=None, message=None, color=None):
    top, left, bottom, right = map(argument, (top, left, bottom, right))
    message = argument(message, "Fehler an markierter Stelle!")
    color = argument(color, "BG+/BG")
    if None in (top, left, bottom, right):
        return False
    screen = vm.terminal
    saved = tpc.snapshot(screen, 0, 0, 24, 79)
    try:
        color_window(screen, top, left, bottom, right, color)
        position = top - 5 if bottom + 5 > screen.row_count - 7 else bottom + 5
        vm.invoke("WAITFORKEY", [message, None, position])
    finally:
        saved.restore()


DIALOG_FUNCTIONS = {
    "FLAGGE": flag, "COLORDEF": tpc.color_def, "MENUMASK": menu_mask, "JANEIN": yes_no,
    "EINGABE": entry, "WAITFORKEY": wait_for_key, "FORUPDATE": for_update, "TASTE": taste,
    "SHOWERROR": show_error, "NACHFRAGE": ask, "POPUP": popup, "POPUP2": popup2, "MENUCOLOR": menu_color,
    "SHADOWBOX": shadow_box, "CHECKPRN": check_printer,
}
