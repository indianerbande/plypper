"""Text menus, profile files and local file selection for the TPC library."""

from fnmatch import fnmatchcase
from pathlib import Path

from .choice import achoice
from .forms import Get
from .oop import SINGLE_FRAME, ScreenSnapshot
from .tpc_data import TPC_DATA, delete_ext, memo_lines
from .storage import FilePaths, atomic_write, data_path
from .tpc_files import TPC_FILES
from .terminal import color_attribute
from .tool_screen import color_window, display_box, set_clear_character
from .tool_video import font_load, font_select
from .tpc_tables import TPC_TABLES


STANDARD_COLOR = "W+/B    ,W+/R    ,        ,        ,W/B     "
MONO_COLOR = "W+/N    ,I       ,        ,        ,W/N     "
LARGE_GLYPHS = {
    "0": ("█▀▀█", "█  █", "▀▀▀▀"), "1": (" ▄█ ", "  █ ", "  ▀ "), "2": ("▀▀▀█", "█▀▀▀", "▀▀▀▀"),
    "3": ("▀▀▀█", "▀▀▀█", "▀▀▀▀"), "4": ("█ ▄ ", "▀▀█▀", "  ▀ "), "5": ("█▀▀▀", "▀▀▀█", "▀▀▀▀"),
    "6": ("█▀▀▀", "█▀▀█", "▀▀▀▀"), "7": ("█▀▀█", "   █", "   ▀"), "8": ("█▀▀█", "█▀▀█", "▀▀▀▀"),
    "9": ("█▀▀█", "▀▀▀█", "▀▀▀▀"), "A": ("█▀▀█", "█▀▀█", "▀  ▀"), "B": ("█▀▀█", "█▀▀▄", "▀▀▀▀"),
    "C": ("█▀▀▀", "█   ", "▀▀▀▀"), "D": ("█▀▀▄", "█  █", "▀▀▀ "), "E": ("█▀▀▀", "█▀▀ ", "▀▀▀▀"),
    "F": ("█▀▀▀", "█▀▀ ", "▀   "), "G": ("█▀▀▀", "█ ▀█", "▀▀▀▀"),
    "H": ("█  █", "█▀▀█", "▀  ▀"), "I": (" ▀█▀", "  █ ", " ▀▀▀"),
    "·": ("    ", " ██ ", "    "),
    " ": ("    ", "    ", "    "), "_": ("    ", "    ", "▀▀▀▀"),
}


def snapshot(screen, top, left, bottom, right):
    return ScreenSnapshot(screen, (max(0, top), max(0, left),
                                   min(screen.row_count - 1, bottom), min(screen.column_count - 1, right)))


def color_def(vm):
    return MONO_COLOR if vm.terminal.video.screen_mode == 7 else STANDARD_COLOR


def dialog_colors(vm):
    entries = color_def(vm).split(",")
    entries[0], entries[1] = entries[1], entries[0]
    return ",".join(entries)


def menu_mask(vm, title="", filler="░"):
    screen = vm.terminal
    title = title or ""
    set_clear_character(screen, "░" if filler is None else filler)
    fill = bytes((screen.clear_character,)).decode("cp437")
    standard, enhanced, *_ = color_def(vm).split(",")
    screen.set_color(standard)
    edge = color_attribute(enhanced)
    width, height = screen.column_count, screen.row_count
    for row in range(height):
        char = {0: " ", 1: "▄", height - 2: "▀", height - 1: " "}.get(row)
        screen.write(row, 0, (char if char is not None else fill) * width,
                     edge if char is not None else screen.standard)
    screen.write(0, max(0, (width - len(title)) // 2), title, edge)
    set_clear_character(screen)


def shadow_box(screen, bounds, frame=None):
    top, left, bottom, right = bounds
    color_window(screen, max(0, top + 1), max(0, left + 2),
                 min(screen.row_count - 1, bottom + 1), min(screen.column_count - 1, right + 2), "W/N")
    display_box(screen, top, left, bottom, right, SINGLE_FRAME + " " if frame is None else frame)


def menu_items(text):
    count = text.count("|") + 1
    items = [item for item in text.split("|") if item]
    return items + [""] * (count - len(items))


def popup2(vm, items=None, row=None, col=None, direction=None, colors=None, refresh=None):
    colors = "N+/N" if colors is None else colors
    return popup(vm, items, row, col, refresh, color=colors[:colors.find("/") + 2], upward=bool(direction))


def popup(vm, items=None, row=None, col=None, refresh=None, *, color=None, upward=False):
    items = menu_items(items if items is not None else "ENDE")
    top, left = int(row or 0), int(col or 0)
    width = max(map(len, items))
    bottom, right = top + 3 + len(items), left + 7 + width
    screen = vm.terminal
    saved = snapshot(screen, top, left, bottom + 1, right + 2) if refresh is not False else None
    try:
        if color is None:
            shadow_box(screen, (top, left, bottom, right))
        else:
            rows = range(bottom, top - 1, -1) if upward else range(top, bottom + 1)
            for y in rows:
                color_window(screen, y, left, y, right, color)
                vm.tools_millisec(25)
        for index, item in enumerate(items, top + 2):
            if 0 <= index < screen.row_count and 0 <= left + 2 < screen.column_count:
                vm.form.prompt(index, left + 2, ("  " + item).ljust(width + 4))
        vm.form.wrap_menu = True
        return vm.form.menu(1)
    finally:
        vm.form.wrap_menu = False
        if saved is not None:
            saved.restore()


def ask(vm, title=None, message=None, choices=None, initial=None, colors=None):
    screen = vm.terminal
    title = title or ""
    lines = menu_items(message if message is not None else "Bitte bestätigen Sie mit Return!")
    choices = choices if choices is not None else ["OK"]
    if not choices:
        return "OA"
    prompt_width = sum(len(choice) + 2 for choice in choices)
    width = max([len(title), prompt_width, *map(len, lines)]) + 4
    height = len(lines) + 7
    row = max(0, (screen.row_count - 1 - height) // 2)
    col = max(0, (screen.column_count - 1 - width) // 2)
    prompt_col = max(0, (screen.column_count - 1 - prompt_width) // 2 + 1)
    saved = snapshot(screen, row, col, row + height + 3, col + width + 3)
    try:
        screen.set_color(dialog_colors(vm) if colors is None else colors)
        shadow_box(screen, (row, col, row + height, col + width))
        screen.write(row + 2, col + 2, title)
        for index, line in enumerate(lines, row + 4):
            if index < screen.row_count:
                screen.write(index, col + 2, line)
        prompt_row = min(row + height - 2, screen.row_count - 1)
        for choice in choices:
            if prompt_col < screen.column_count:
                vm.form.prompt(prompt_row, prompt_col, choice)
            prompt_col += len(choice) + 2
        selected = vm.form.menu(initial if initial is not None else 1)
        return choices[selected - 1].strip() if selected else "OA"
    finally:
        saved.restore()


def flag(vm, message=None, row=None, col=None, erase=False, seconds=0):
    screen = vm.terminal
    message = " " * 10 if message is None else message
    top, left = int(row or 0), int(col or 0)
    bounds = top, left, top + 4, left + len(message) + 6
    saved = snapshot(screen, top, left, bounds[2] + 2, bounds[3] + 2) if erase else None
    cursor = screen.row, screen.col
    shadow_box(screen, bounds)
    screen.write(top + 2, left + 3, message)
    vm.tools_millisec((seconds or 0) * 1000)
    if saved is not None:
        saved.restore()
    screen.cursor(*cursor)


def big_string(vm, text=None):
    char = "" if text is None else text[:1]
    return list(LARGE_GLYPHS.get(char, ("┌──┐", "│  │", "└──┘")))


def draw_char(vm, row=None, col=None, text=None, spacing=None):
    screen = vm.terminal
    row, col = int(row or 0), screen.col if col is None else int(col)
    screen.cursor(row, col)
    advance = 4 + (1 if spacing is None else int(spacing))
    for char in text:
        for dy, line in enumerate(big_string(vm, char)):
            if 0 <= row + dy < screen.row_count and col < screen.column_count and col + len(line) > 0:
                screen.write(row + dy, max(0, col), line[max(0, -col):])
        screen.cursor(row + 2, col + 4)
        col += advance


def taste(vm):
    console = vm.console_output
    try:
        vm.console_output = False
        vm.wait_for_key("", binding_site=("TASTE", 267))
    finally:
        vm.console_output = console


def wait_for_key(vm, message=None, colors=None, position=None):
    screen = vm.terminal
    message = "Drücken Sie eine Taste" if message is None else message
    row = 12 if position is None else int(position)
    col = (screen.column_count - 1 - len(message)) // 2
    top, left, bottom, right = row - 2, col - 4, row + 2, col + len(message) + 4
    saved = snapshot(screen, top, left, bottom + 1, right + 2)
    try:
        screen.set_color(dialog_colors(vm) if colors is None else colors)
        color_window(screen, top + 1, left + 2, bottom + 1, right + 2, "W/N")
        color_window(screen, top, left, bottom, right, "R+/R")
        screen.write(row, col, message)
        screen.set_cursor_style(0)
        taste(vm)
        return True
    finally:
        saved.restore()


def for_update(vm):
    wait_for_key(vm, "Funktion " + vm.current_routine + "() noch nicht implementiert ...")


def show_error(vm, top=None, left=None, bottom=None, right=None, message=None, color=None):
    if None in (top, left, bottom, right):
        return False
    screen = vm.terminal
    saved = snapshot(screen, 0, 0, 24, 79)
    try:
        color_window(screen, top, left, bottom, right, color or "BG+/BG")
        position = top - 5 if bottom + 5 > screen.row_count - 7 else bottom + 5
        wait_for_key(vm, "Fehler an markierter Stelle!" if message is None else message, position=position)
    finally:
        saved.restore()


def entry(vm, title=None, message=None, initial=None, width=None, picture=None, colors=None):
    from .runtime import Cell

    screen = vm.terminal
    vm.form.scoreboard = False
    width = 40 if width is None else int(width)
    message = message or ""
    outer_width = max(len(message), width) + 6
    left = (screen.column_count - 1 - outer_width) // 2
    right = left + outer_width
    saved = snapshot(screen, 9, left, 17, right + 2)
    try:
        shadow_box(screen, (9, left, 15, right))
        screen.write(10, left + 2, title or "")
        screen.write(12, left + 3, message)
        cell = Cell(" " * width if initial is None else initial)
        field = Get(13, left + 3, cell, "X" * width if picture is None else picture, None)
        screen.set_cursor_style(1)
        vm.read_get_fields([field])
        return cell.value.strip(" ")
    finally:
        saved.restore()
        screen.set_cursor_style(0)


def yes_no(vm, title=None, message=None, default=None, colors=None, *, shadow_color="W/N", binding_arguments=()):
    screen = vm.terminal
    title, message = title or "", message or ""
    width = max(len(message), len(title)) + 8
    center = screen.column_count - 1
    left = (center - width) // 2
    right = left + width
    saved = snapshot(screen, 5, left, 11, right + 2)
    try:
        screen.set_color(dialog_colors(vm) if colors is None else colors)
        color_window(screen, 6, left + 2, 11, right + 2, shadow_color)
        display_box(screen, 5, left, 10, right, " " * 9)
        display_box(screen, 6, left + 2, 9, right - 2, "╔═╗║╝═╚║ ")
        if title:
            screen.write(6, (center - len(title)) // 2, " " + title + " ")
        screen.write(7, (center - len(message)) // 2, message)
        vm.form.prompt(8, center // 2 - 5, " Ja ")
        vm.form.prompt(8, center // 2, " Nein ")
        choice = vm.form.menu(1 if default in (None, "JA") else 2, binding_arguments=binding_arguments)
        return ("OA", "JA", "NEIN")[choice]
    finally:
        saved.restore()


def password(vm):
    from .runtime import Cell

    screen = vm.terminal
    saved = snapshot(screen, 9, 26, 14, 53)
    try:
        color_window(screen, 10, 28, 14, 53, "W/N")
        display_box(screen, 9, 26, 13, 51, SINGLE_FRAME + " ")
        screen.write(11, 29, "Passwort")
        screen.set_color("N/N,N/N")
        cell = Cell(" " * 10)
        vm.read_get_fields([Get(11, 38, cell, None, None, invisible=True)])
        return cell.value.strip(" ")
    finally:
        saved.restore()


def set_tpc_font(vm):
    name = delete_ext(vm, vm.program_path.name) + ".FNT"
    if data_path(name, "").is_file():
        font_load(vm.terminal, name, 2, True)
        font_select(vm.terminal, 2)


def profile_get(vm, section, key, filename):
    if not all(isinstance(item, str) and item for item in (section, key, filename)):
        return ""
    content = vm.memo_read(filename)
    active = False
    for raw in memo_lines(content):
        line = raw.strip(" ")
        if line.startswith("["):
            if active:
                break
            active = line.upper().startswith("[" + section.upper())
        elif active and line.upper().startswith(key.upper()):
            return vm.invoke("TOKEN", [line, "=", 2]).rstrip(" ")
    return ""


def make_ini(vm, filename, descriptions, sections, keys, defaults):
    from .runtime import Cell

    if len(sections) != len(keys):
        return False
    for i, label in enumerate(descriptions):
        descriptions[i] = label[:30].ljust(30)
        defaults[i] = defaults[i][:80].ljust(80)
    screen = vm.terminal
    saved = ScreenSnapshot(screen)
    scoreboard = vm.form.scoreboard
    try:
        vm.form.scoreboard = False
        screen.set_color("W+/B,W+/R")
        screen.box_rectangle(4, 4, 20, min(75, screen.column_count - 1), SINGLE_FRAME, " ", None)
        while descriptions:
            choices = [f"{label}: {value[:30]}" for label, value in zip(descriptions, defaults)]
            selected = achoice(screen, vm.evaluate_macro, vm.invoke, 8, 6, 18, 73, choices)
            if not selected:
                break
            cell = Cell(defaults[selected - 1])
            vm.form.read([Get(screen.row, 38, cell, "@S36", None)])
            defaults[selected - 1] = cell.value
    finally:
        vm.form.scoreboard = scoreboard
        saved.restore()
    entries = {}
    for section, key, value in zip(sections, keys, defaults):
        entries.setdefault(section, []).append(key + "=" + value.strip(" "))
    content = "".join(f"[{vm.case_text(section, True)}]\r\n\r\n" + "\r\n".join(lines) + "\r\n\r\n"
                      for section, lines in entries.items())
    path = FilePaths.native(filename)
    if path.is_file():
        atomic_write(FilePaths.native(delete_ext(vm, filename) + ".SIK"), path.read_bytes())
    atomic_write(path, content.encode("cp437"))
    return True


def file_select(vm, mask=None):
    screen = vm.terminal
    saved = ScreenSnapshot(screen)
    directory = Path.cwd()
    mask = (mask or "*.*").casefold()
    try:
        screen.set_color("W+/B,W+/R")
        while True:
            folders = sorted(directory.iterdir(), key=lambda path: path.name.casefold())
            entries = [directory.parent] + [path for path in folders if path.is_dir()]
            entries += [path for path in folders if path.is_file()
                        and (mask == "*.*" or fnmatchcase(path.name.casefold(), mask))]
            labels = ["[..]"] + [f"[{path.name}]" if path.is_dir() else path.name for path in entries[1:]]
            right = min(74, screen.column_count - 1)
            bottom = min(20, screen.row_count - 1)
            shadow_box(screen, (4, 4, bottom, right))
            screen.write(5, 6, f"Dateiauswahl: {directory}")
            choice = achoice(screen, vm.evaluate_macro, vm.invoke, 7, 6, bottom - 1, right - 1, labels)
            if not choice:
                return ""
            selection = entries[choice - 1]
            if selection.is_file():
                return str(selection)
            directory = selection
    finally:
        saved.restore()


TPC_FUNCTIONS = {
    **TPC_DATA,
    **TPC_TABLES,
    "MENUMASK": menu_mask,
    "POPUP": popup,
    "NACHFRAGE": ask,
    "COLORDEF": color_def,
    "FLAGGE": flag,
    "PROFILEGET": profile_get,
    "MAKEINI": make_ini,
    **TPC_FILES,
    "DRAWCHAR": draw_char,
    "FORUPDATE": for_update,
    "SETTPCFONT": set_tpc_font,
    "ASC2BIGSTR": big_string,
    "POPUP2": popup2,
    "SHADOWBOX": lambda vm, top, left, bottom, right, frame=None: shadow_box(
        vm.terminal, (top, left, bottom, right), frame),
    "TASTE": taste,
    "SHOWERROR": show_error,
    "EINGABE": entry,
    "JANEIN": yes_no,
    "WAITFORKEY": wait_for_key,
    "GETPWD": password,
}
