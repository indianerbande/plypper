"""Text menus, profile files and local file selection for the TPC library."""

from fnmatch import fnmatchcase
from pathlib import Path

from .choice import achoice
from .oop import SINGLE_FRAME, ScreenSnapshot
from .storage import FilePaths, atomic_write
from .tool_screen import color_window


STANDARD_COLOR = "W+/B    ,W+/R    ,        ,        ,W/N     "
LARGE_GLYPHS = {
    "0": ("█▀▀█", "█  █", "▀▀▀▀"), "1": (" ▄█ ", "  █ ", "  ▀ "), "2": ("▀▀▀█", "█▀▀▀", "▀▀▀▀"),
    "3": ("▀▀▀█", "▀▀▀█", "▀▀▀▀"), "4": ("█ ▄ ", "▀▀█▀", "  ▀ "), "5": ("█▀▀▀", "▀▀▀█", "▀▀▀▀"),
    "6": ("█▀▀▀", "█▀▀█", "▀▀▀▀"), "7": ("█▀▀█", "   █", "   ▀"), "8": ("█▀▀█", "█▀▀█", "▀▀▀▀"),
    "9": ("█▀▀█", "▀▀▀█", "▀▀▀▀"), "A": ("█▀▀█", "█▀▀█", "▀  ▀"), "B": ("█▀▀█", "█▀▀▄", "▀▀▀▀"),
    "C": ("█▀▀▀", "█   ", "▀▀▀▀"), "D": ("█▀▀▄", "█  █", "▀▀▀ "), "E": ("█▀▀▀", "█▀▀ ", "▀▀▀▀"),
    "F": ("█▀▀▀", "█▀▀ ", "▀   "), "G": ("█▀▀▀", "█ ▀█", "▀▀▀▀"),
    " ": ("    ", "    ", "    "), "_": ("    ", "    ", "▀▀▀▀"),
}


def snapshot(screen, top, left, bottom, right):
    return ScreenSnapshot(screen, (max(0, top), max(0, left),
                                   min(screen.row_count - 1, bottom), min(screen.column_count - 1, right)))


def menu_mask(vm, title="", filler="░"):
    screen = vm.terminal
    title = title or ""
    fill = (filler or "░")[0]
    screen.set_color("W+/B")
    width, height = screen.column_count, screen.row_count
    for row in range(height):
        char = {0: " ", 1: "▄", height - 2: "▀", height - 1: " "}.get(row)
        screen.write(row, 0, (char if char is not None else fill) * width,
                     0x4F if char is not None else screen.standard)
    screen.write(0, max(0, (width - len(title)) // 2), title, 0x4F)


def shadow_box(screen, bounds):
    top, left, bottom, right = bounds
    color_window(screen, max(0, top + 1), max(0, left + 2),
                 min(screen.row_count - 1, bottom + 1), min(screen.column_count - 1, right + 2), "W/N")
    screen.box_rectangle(top, left, bottom, right, SINGLE_FRAME, " ", None)


def popup(vm, items=None, row=None, col=None, refresh=None):
    items = (items if items is not None else "ENDE").split("|")
    top, left = int(row or 0), int(col or 0)
    width = max(map(len, items))
    bottom, right = top + 3 + len(items), left + 7 + width
    screen = vm.terminal
    saved = snapshot(screen, top, left, bottom + 1, right + 2) if refresh is not False else None
    wrap = vm.form.wrap_menu
    try:
        shadow_box(screen, (top, left, bottom, right))
        for index, item in enumerate(items, top + 2):
            if 0 <= index < screen.row_count and 0 <= left + 2 < screen.column_count:
                vm.form.prompt(index, left + 2, ("  " + item).ljust(width + 4))
        vm.form.wrap_menu = True
        return vm.form.menu(1)
    finally:
        vm.form.wrap_menu = wrap
        if saved is not None:
            saved.restore()


def ask(vm, title=None, message=None, choices=None, initial=None, colors=None):
    screen = vm.terminal
    title = title or ""
    lines = (message if message is not None else "Bitte bestätigen Sie mit Return!").split("|")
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
        screen.set_color(colors or "W+/R,W+/B")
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
    screen.pause(int((seconds or 0) * 1000))
    if saved is not None:
        saved.restore()
    screen.cursor(*cursor)


def draw_char(vm, row, col, text, mode=1):
    if mode != 1:
        raise ValueError("DRAWCHAR supports block text mode 1")
    screen = vm.terminal
    row, col = int(row), int(col)
    glyphs = [LARGE_GLYPHS.get(char.upper(), (char.ljust(4), "    ", "    ")) for char in text]
    for index in range(3):
        if 0 <= row + index < screen.row_count and 0 <= col < screen.column_count:
            screen.write(row + index, col, " ".join(glyph[index] for glyph in glyphs))


def profile_get(vm, section, key, filename):
    if not all(isinstance(item, str) and item for item in (section, key, filename)):
        return ""
    content = vm.memo_read(filename)
    active = False
    for raw in content.splitlines():
        line = raw.strip(" ")
        if line.startswith("["):
            if active:
                break
            active = line.upper().startswith("[" + section.upper())
        elif active and line.upper().startswith(key.upper()):
            parts = line.split("=")
            return parts[1].rstrip(" ") if len(parts) > 1 else ""
    return ""


def make_ini(vm, filename, descriptions, sections, keys, defaults):
    from .runtime import Cell

    if len({len(x) for x in (descriptions, sections, keys, defaults)}) != 1:
        return False
    values = list(defaults)
    screen = vm.terminal
    saved = ScreenSnapshot(screen)
    try:
        screen.set_color("W+/B,W+/R")
        shadow_box(screen, (4, 4, 20, min(75, screen.column_count - 1)))
        while values:
            choices = [f"{label[:30]:30}: {value}" for label, value in zip(descriptions, values)]
            selected = achoice(screen, vm.evaluate_macro, vm.invoke, 8, 6, 18, 73, choices)
            if not selected:
                break
            values[selected - 1] = vm.form.read_text(Cell(values[selected - 1][:36].ljust(36)),
                                                      screen.row, 38, True, "")
    finally:
        saved.restore()
    entries = {}
    for section, key, value in zip(sections, keys, values):
        entries.setdefault(section.upper(), []).append(f"{key}={value.strip()}")
    content = "".join(f"[{section}]\r\n\r\n" + "\r\n".join(lines) + "\r\n\r\n"
                      for section, lines in entries.items())
    path = FilePaths.native(filename)
    if path.is_file():
        atomic_write(path.with_suffix(".SIK"), path.read_bytes())
    atomic_write(path, content.encode("cp437"))
    return True


def pick_field(vm, record, field, alias=None):
    if vm.work_areas.current.table is None:
        return None
    area = vm.work_areas.field_area(alias)
    saved = area.position, area.off_order_record, area.bof_hit, area.eof_override, area.found
    try:
        area.go_to(record)
        return area.field_get(area.field_pos(field))
    finally:
        area.position, area.off_order_record, area.bof_hit, area.eof_override, area.found = saved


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
    "MENUMASK": menu_mask,
    "POPUP": popup,
    "NACHFRAGE": ask,
    "COLORDEF": lambda vm: STANDARD_COLOR,
    "FLAGGE": flag,
    "PROFILEGET": profile_get,
    "MAKEINI": make_ini,
    "PICKFIELD": pick_field,
    "DRAWCHAR": draw_char,
    "FORUPDATE": lambda vm: vm.oop_wait_for_key("Funktion noch nicht implementiert ..."),
    # Font selection is supplied by the host text surface.
    "SETTPCFONT": lambda vm: None,
}
