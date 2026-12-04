"""OOP.LIB file list formatting and the NCWindow directory browser."""

import os
from pathlib import Path
from string import ascii_uppercase

from .clipper_tools import like
from .storage import FilePaths
from .tool_system import disk_ready
from .oop_classes import new_instance
from .terminal import color_attribute


def parameters(arguments, count):
    from .runtime import Cell

    cells = [arg if isinstance(arg, Cell) else Cell(arg) for arg in arguments[:count]]
    cells.extend(Cell() for _ in range(count - len(cells)))
    return cells


def left(vm, value, count):
    if not isinstance(value, str):
        return vm.signal_error("LEFT", 1124, [value, count])
    return value[:count]


def name_of(vm, extension=None, *_):
    stem = vm.invoke("DELEXTENSION", [vm.invoke("DELPATH", [vm.case_text(vm.exe_name(), True)])])
    return vm.apply_binary("ADD", stem + ".", left(vm, extension, 3))


def upright(vm, text=None, *_):
    initial = left(vm, text, 1)
    if not isinstance(text, str):
        length = vm.len(text)
        remainder = vm.signal_error("RIGHT", 1125, [text, vm.apply_binary("SUBTRACT", length, 1)])
    else:
        remainder = text[1:]
    return vm.apply_binary("ADD", vm.case_text(initial, True), remainder)


def bar_to_file(vm, bar=None, *_):
    if vm.valtype(bar) != "C":
        return ""
    name = vm.case_text(bar[:8].strip(" ") + "." + bar[9:12].strip(" "), True)
    return ".." if name == "..." else name


def change_case(vm, text, uppercase):
    if isinstance(text, str):
        return vm.case_text(text, uppercase)
    return vm.signal_error("UPPER" if uppercase else "LOWER", 1102 if uppercase else 1103, [text])


def prep_name(vm, *args):
    name, flags = parameters(args, 2)
    attributes = flags.value
    separator = " "
    if vm.apply_binary("CONTAINS", "L", attributes):
        pass
    elif vm.apply_binary("CONTAINS", "S", attributes):
        name.value = vm.case_text(left(vm, name.value, 1), True) + vm.case_text(name.value[1:], False)
        separator = "░"
    elif vm.apply_binary("CONTAINS", "D", attributes):
        name.value = change_case(vm, name.value, True)
        if "HD" in attributes:
            separator = "▒"
    elif vm.apply_binary("CONTAINS", "H", attributes):
        name.value = vm.case_text(left(vm, name.value, 1), True) + vm.case_text(name.value[1:], False)
        separator = "▒"
    else:
        name.value = change_case(vm, name.value, False)
    if vm.apply_binary("CONTAINS", ".", name.value) and ".." not in name.value:
        base, _, suffix = name.value.partition(".")
        name.value = base[:8].ljust(8) + separator + suffix[:3].ljust(3)
    return name.value


def files_as_bar(vm, *args):
    name, size, date, time, flags = parameters(args, 5)
    name.value = vm.apply_binary("ADD", name.value, " " * 12)[:12]
    number = vm.str(size.value) if vm.valtype(size.value) == "N" else vm.signal_error("STR", 1099, [size.value])
    size_text = vm.alltrim(number).rjust(9)[-9:]
    date_text = vm.dates.render(date.value) if vm.valtype(date.value) == "D" else vm.signal_error("DTOC", 1118, [date.value])
    time.value = " " + left(vm, time.value, 5)
    flags.value = vm.apply_binary("ADD", flags.value, " " * 6)[:6]
    if "L" in flags.value:
        drive = name.value[3:4]
        date_text, time.value = " " * 8, " " * 6
        if vm.invoke("DRIVETYPE", [drive]) == 2:
            size_text = "\x10Floppy \x11"
        elif vm.invoke("DISKTYPE", [drive]) == 248:
            size_text = "\x10Harddsk\x11"
        elif vm.invoke("NETDISK", [drive]):
            size_text = "\x10Server \x11"
    if "D" in flags.value:
        category = "UP--DIR" if name.value.startswith("..") else "HID-DIR" if "H" in flags.value else "SUB-DIR"
        size_text = "\x10" + category + "\x11"
    return "│".join((prep_name(vm, name, flags), size_text, date_text, time.value + flags.value))


def get_media(vm, *_):
    return [f"[- {drive}: -]" for drive in ascii_uppercase if disk_ready(drive)]


def for_update(vm, *_):
    message = vm.invoke("MESSAGE", [])
    text = "Die Funktion " + vm.current_routine + " ist noch nicht implementiert."
    vm.get_member(message, "NEWMESSAGE", [text, "System Information"])
    vm.get_member(message, "SHOW", [])


def mark_files(vm, window=None, mark=None, *_):
    dialog = vm.invoke("KEYINPUT", [])
    enable = mark is not False
    title, prompt = ("Auswählen", "Auswahl der Dateien") if enable else ("Auswahl rückgängig", "Auswahl rückgängig machen")
    vm.get_member(dialog, "NEWKEYINPUT", ["*.*         ", "@K XXXXXXXXXXXX", 12, prompt, title])
    vm.get_member(dialog, "READ", [])
    pattern = vm.get_member(dialog, "VALUE").strip(" ").upper()
    vm.get_member(dialog, "HIDE", [])
    if pattern and vm.valtype(window) == "O":
        marks = vm.get_member(vm.get_member(window, "ARRAYTAB"), "MARKED")
        for idx, bar in enumerate(vm.get_member(window, "FILELIST")):
            name = bar_to_file(vm, bar)
            if name != ".." and like(pattern, name):
                marks[idx] = enable


COLORS = ("STANDARDHIGHLIGHT", "STANDARDLOWLIGHT", "MARKEDHIGHLIGHT", "MARKEDLOWLIGHT",
          "MESSAGES", "ALERTS", "SPECIAL", "HELP")
COLOR_DEFAULTS = ("N/BG", "BG+/B", "RG+/BG", "RG+/B", "N/W", "W+/R", "RG+/RG", "W+/RB")


def set_colors(vm, obj, *args):
    for name, default, cell in zip(COLORS, COLOR_DEFAULTS, parameters(args, 8)):
        obj.values[name] = default if cell.value is None else cell.value
    return obj


def set_position(vm, obj, *args):
    for name, default, cell in zip(("ROW", "COLUMN", "DELTAROWS"), (0, 0, 21), parameters(args, 3)):
        obj.values[name] = default if cell.value is None else cell.value
    return obj


def configure(vm, obj, *args):
    disk, path, wildcard = parameters(args, 3)
    vm.invoke("MAKESYSTEM", [])
    v = obj.values
    v.update(WINDOWID=0, DISK=vm.invoke("DISKNAME", []) + ":" if disk.value is None else disk.value,
             PATH=vm.invoke("DIRNAME", []).rstrip("\\") + "\\" if path.value is None else path.value,
             WILDCARD="*.*" if wildcard.value is None else wildcard.value, FILELIST=[], MEDIALIST=[], MARKEDFILES=[],
             ATTRIBUTES="HDSR", ARRAYTAB=vm.invoke("TBARRAY", []), SELCHAR="", SELNUM=1,
             LISACTIVE=False, LSHOWSTATUS=False)
    for name in "LREFRESH LSHOWSHADOW LSHOWMEDIA LQUITESCAPE LMARKABLE LMOVABLE LSIZEABLE LDOWNAFTINS LQUITONESC".split():
        v[name] = True
    set_position(vm, obj)
    return set_colors(vm, obj)


def refresh_files(vm, obj):
    v = obj.values
    location = v["DISK"] + v["PATH"] + v["WILDCARD"]
    if os.name != "nt" and location.startswith(":"):
        location = location[1:]
    rows = []
    if os.name != "nt":
        mask = Path(location.replace("\\", "/"))
        location = str(FilePaths.native(str(mask.parent)) / mask.name)
    for name, size, date, time, flags in vm.file_search.directory(location, v["ATTRIBUTES"]):
        if name == ".":
            continue
        category = 1 if name == ".." else next((i for i, char in enumerate("DSH", 2) if char in flags), 5)
        rows.append((category, files_as_bar(vm, name, size, date, time, flags)))
    v["MEDIALIST"] = get_media(vm) if v["LSHOWMEDIA"] else []
    for label in v["MEDIALIST"]:
        rows.append((6, files_as_bar(vm, label, 0, vm.invoke("DATE", []), "", "L")))
    v["FILELIST"] = [bar for _, bar in sorted(rows, key=lambda row: (row[0], row[1].encode("cp437")))]
    return obj


def refresh_array(vm, obj):
    v = obj.values
    height = v["DELTAROWS"] - (2 if v["LSHOWSTATUS"] else 0)
    vm.get_member(v["ARRAYTAB"], "TBARRAYNEW", [v["FILELIST"], 3, 2, min(height, len(v["FILELIST"]) + 2), 39])
    return obj


def refresh_marked(vm, obj):
    v = obj.values
    marks = vm.get_member(v["ARRAYTAB"], "MARKED")
    v["MARKEDFILES"] = [v["DISK"] + v["PATH"] + bar_to_file(vm, bar)
                        for pos, bar in enumerate(v["FILELIST"]) if vm.array_get(marks, pos + 1)]
    return obj


def draw_box(vm, obj):
    screen, v = vm.terminal, obj.values
    height, row, col = (v[x] for x in ("DELTAROWS", "ROW", "COLUMN"))
    if not v["WINDOWID"]:
        v["WINDOWID"] = screen.open_window(row, col, row + height, col + 39, True)
    else:
        screen.select_window(v["WINDOWID"])
    screen.window_mode = (v["LMOVABLE"],) * 4
    low = color_attribute(v["STANDARDLOWLIGHT"])
    screen.box_rectangle(0, 0, height, 39, "╔═╗║╝═╚║", " ", low)
    for line, junction in ((0, "╤"), (height, "╧")):
        screen.write(line, 1, junction.join("═" * width for width in (12, 9, 8, 0)), low)
    for line in range(1, height):
        screen.write(line, 1, "            │         │        │", low)
    if v["LSHOWSTATUS"]:
        for line, border in enumerate(("╟────────────┴─────────┴────────┴──────╢", "║" + " " * 38 + "║",
                                        "╚" + "═" * 38 + "╝"), height):
            screen.write(line, 0, border, low)
    for col, label in ((5, "Name"), (17, "Größe"), (26, "Datum"), (34, "Zeit")):
        screen.write(1, col, label, color_attribute(v["MARKEDLOWLIGHT"]))
    location = " " + v["DISK"] + "\\" + v["PATH"] + " "
    while "\\\\" in location:
        location = location.replace("\\\\", "\\")
    if len(location) > 38:
        location = location[:4] + "..." + location[-31:]
        start = 1
    else:
        start = (40 - len(location)) // 2
    screen.write(0, start, location, color_attribute(v["STANDARDHIGHLIGHT"]))
    return obj


def hide(vm, obj):
    v = obj.values
    if v["WINDOWID"]:
        if isinstance(v["BACKGROUND"], str):
            vm.terminal.restore_screen(0, 0, v["DELTAROWS"] + 2 * v["LSHOWSTATUS"], 39, v["BACKGROUND"])
        v["LISACTIVE"] = False
        vm.terminal.select_window(v["WINDOWID"])
        vm.terminal.close_window()
    return obj


def show(vm, obj, *args):
    v = obj.values
    display_only = parameters(args, 1)[0].value
    if v["LISACTIVE"]:
        hide(vm, obj)
    v["BACKGROUND"] = vm.terminal.save(0, 0, v["DELTAROWS"], 39)
    refresh_files(vm, obj)
    refresh_array(vm, obj)
    tab = v["ARRAYTAB"]
    if display_only:
        draw_box(vm, obj)
        vm.get_member(tab, "SHOW", [None, True])
        return obj
    while True:
        if v["LREFRESH"]:
            refresh_files(vm, obj)
            v["LREFRESH"] = False
        refresh_marked(vm, obj)
        v["DELTAROWS"] += 2 * v["LSHOWSTATUS"]
        v["LSHOWSTATUS"] = bool(v["MARKEDFILES"])
        v["DELTAROWS"] -= 2 * v["LSHOWSTATUS"]
        vm.member_reference(tab, "BOTTOM", None).value = min(v["DELTAROWS"], len(v["FILELIST"]) + 2)
        draw_box(vm, obj)
        if v["LSHOWSTATUS"]:
            sizes = (vm.invoke("FILESIZE", [name]) for name in v["MARKEDFILES"])
            total = sum(size for size in sizes if size >= 0)
            text = f"{total:,} Byte in {len(v['MARKEDFILES'])} ausgew. Dateien".replace(",", ".")
            vm.terminal.write(v["DELTAROWS"] + 1, 1, vm.center(text, 38), color_attribute(v["MARKEDLOWLIGHT"]))
        vm.get_member(tab, "SHOW", [])
        key = vm.get_member(tab, "LASTKEYPRESSED")
        if key == 27 and v["LQUITONESC"]:
            break
        if key in (43, 45):
            mark_files(vm, obj, key == 43)
            continue
        if key not in (13, 22):
            continue
        active = vm.get_member(tab, "ACTIVE")
        bar = vm.array_get(v["FILELIST"], active)
        filename = bar_to_file(vm, bar)
        if key == 22:
            if v["LMARKABLE"] and filename != "..":
                marks = vm.get_member(tab, "MARKED")
                marks[active - 1] = not marks[active - 1]
                if v["LDOWNAFTINS"] and active < len(marks):
                    vm.member_reference(tab, "ACTIVE", None).value = active + 1
            continue
        v.update(SELNUM=active, SELCHAR=bar)
        flags = bar[-6:]
        if "L" in flags:
            v["DISK"] = bar[3:4] + ":"
            v["PATH"] = vm.invoke("DIRNAME", [v["DISK"]]).rstrip("\\") + "\\"
        elif "D" in flags:
            if filename == "..":
                v["PATH"] = vm.invoke("DELLASTDIR", [v["PATH"]])
            else:
                v["PATH"] += filename.rstrip(".") + "\\"
        else:
            v["SELCHAR"] = v["DISK"] + v["PATH"] + filename
            refresh_marked(vm, obj)
            break
        refresh_files(vm, obj)
        refresh_array(vm, obj)
    return obj


def nc_window(vm, *_):
    fields = ("ARRAYTAB ROW COLUMN DELTAROWS DISK PATH FILELIST MARKEDFILES MEDIALIST WILDCARD ATTRIBUTES "
              "SELCHAR SELNUM LISACTIVE LREFRESH LSHOWSHADOW LSHOWMEDIA LSHOWSTATUS LQUITESCAPE LMARKABLE "
              "LMOVABLE LSIZEABLE LDOWNAFTINS LQUITONESC BACKGROUND").split()
    methods = {"NEWWINDOW": configure, "SETPOSITION": set_position, "COLORS": set_colors, "SHOW": show,
               "HIDE": hide, "DRAWBOX": draw_box, "REFRESHWIN": refresh_files, "REFRESHARR": refresh_array,
               "REFRESHMARKED": refresh_marked, "SIZE": lambda vm, obj: obj}
    return new_instance(vm, "NCWINDOW", fields + list(COLORS), methods, readonly=("WINDOWID",))


OOP_FILE_FUNCTIONS = {
    "NCWINDOW": nc_window, "PREPNAME": prep_name, "FILESASBAR": files_as_bar, "BAR2FILE": bar_to_file,
    "MARKFILES": mark_files, "NAMEOF": name_of, "UPRIGHT": upright, "GETMEDIA": get_media, "FORUPDATE": for_update,
}
