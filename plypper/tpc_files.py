"""TPC.LIB file recognition, directory trees and text-mode file pickers."""

import os
from pathlib import Path
from string import ascii_uppercase

from . import tool_system
from .choice import achoice
from .oop import ScreenSnapshot, SINGLE_FRAME
from .storage import FilePaths
from .tool_screen import color_window


SIGNATURES = (
    (b"\x03", "DBASE"), (b"\x83", "DBASEMEMO"), (b"1\xbe", "WORD"),
    (b"\xffWPC", "WORDPERFECT"), (b"{\\rtf", "RTF"), (b"%!PS-Adobe", "POSTSCRIPT"),
)
EXTENSIONS = {
    "COM": "COMMAND", "EXE": "EXECUTABLE", "OVL": "OVERLAY", "SYS": "DEVICEDRIVER",
    "OBJ": "MSOBJECT", "PLL": "PRELINKLIBRARY", "C": "CSOURCE", "BAS": "BASICSOURCE",
    "CLP": "CLIPPERSCRIPT", "LNK": "LINKERSCRIPT", "BAT": "BATCH", "LIB": "MSLIBRARY",
    "INI": "INIT",
}


def file_signature(path):
    try:
        with path.open("rb") as stream:
            return stream.read(10)
    except OSError:
        return b""


def is_dbf(vm, name):
    return file_signature(vm.work_areas.paths.location(name, "", search=True))[:1] in (b"\x03", b"\x83")


def kind_of_file(vm, name):
    path = vm.work_areas.paths.location(name, "", search=True)
    if not path.is_file():
        return "NOFILESPECIFIED"
    header = file_signature(path)
    for signature, kind in SIGNATURES:
        if header.startswith(signature):
            return kind
    extension = name.partition(".")[2]
    if extension == "PR" or (not vm.exact and extension.startswith("PR")):
        return "CLIPPERSOURCE"
    return EXTENSIONS.get(extension, "ASCII")


def pick_field(vm, record, field, alias=None):
    areas = vm.work_areas
    if areas.current.table is None:
        return None
    original = areas.selected
    if alias is not None:
        areas.select_area(alias)
    area = areas.current
    saved = area.position, area.off_order_record, area.bof_hit, area.eof_override, area.found
    try:
        area.go_to(record)
        return vm.evaluate_macro(field)
    finally:
        area.position, area.off_order_record, area.bof_hit, area.eof_override, area.found = saved
        areas.select_area(original)


def drives(vm):
    return "".join(letter for letter in ascii_uppercase if
                   (tool_system.drive_type(letter) if letter in "AB" else tool_system.disk_type(letter)))


def media(vm):
    return [f"[- {letter}: -]" for letter in ascii_uppercase
            if tool_system.disk_path(letter) is not None and tool_system.disk_ready(letter)]


def host_path(vm, name):
    if os.name != "nt" and name.startswith("\\"):
        # A leading DOS separator addresses the program's volume root.
        root = vm.directories.start or Path.cwd()
        return FilePaths.native(str(root / name.lstrip("\\").replace("\\", "/")))
    return FilePaths.native(name)


def path_valid(vm, name, create=False):
    if not isinstance(name, str) or (os.name != "nt" and len(name) > 1 and name[1] == ":"):
        return False
    path = host_path(vm, name)
    if not path.is_absolute():
        root = vm.directories.start or Path.cwd()
        path = FilePaths.native(str(root / path))
    if create:
        try:
            path.mkdir(parents=True, exist_ok=True)
        except OSError:
            return False
    return path.is_dir()


def matching_files(vm, location, mask):
    location = str(Path.cwd()) + os.sep if location is None else location
    pattern = host_path(vm, location + (mask if mask is not None else "*.*"))
    directory = FilePaths.native(str(pattern.parent))
    return [entry[0] for entry in vm.file_search.directory(str(directory / pattern.name))]


def format_files(names):
    formatted = []
    for name in names:
        stem, dot, extension = name.partition(".")
        if not dot:
            stem, extension = "", name
        formatted.append(stem[:8].ljust(8) + "." + extension)
    return formatted


def get_files(vm, location=None, mask=None):
    return format_files(matching_files(vm, location, mask))


def looking_for(vm, path, row):
    from .tpc import flag

    message = "Untersuche Verzeichnisse ..."
    screen = vm.terminal
    width = min(max(len(message), len(path)), max(0, screen.column_count - 9))
    col = max(0, (screen.column_count - 1 - width - 3) // 2)
    if 0 <= row and row + 4 < screen.row_count:
        flag(vm, message[:width].ljust(width + 2), int(row), col)
        screen.write(int(row) + 3, col + 3, path, 0x70)


def whole_path(vm, items, position):
    root = items[0]
    entry = items[int(position) - 1]
    depth = entry.find("─")
    if depth < 0:
        return root
    names = [entry[depth + 1:]]
    for index in range(int(position) - 2, 0, -1):
        if depth <= 1:
            break
        parent = items[index]
        level = parent.find("─")
        if 0 <= level < depth:
            names.append(parent[level + 1:])
            depth = level
    sep = "/" if root.endswith("/") else "\\"
    return root + sep.join(reversed(names)) + sep


def directory_tree(vm, location, connector, result, paths=None):
    from .tpc import snapshot

    screen = vm.terminal
    saved = snapshot(screen, 12, 0, 18, 79) if screen.row_count > 12 else None

    visited = set()

    def visit(directory, prefix):
        try:
            info = directory.stat()
            key = info.st_dev, info.st_ino
            if key in visited:
                return
            visited.add(key)
            children = [entry for entry in directory.iterdir()
                        if entry.is_dir() and not entry.is_symlink() and not entry.name.startswith(".")]
        except OSError:
            return
        for index, child in enumerate(children, 1):
            last = index == len(children)
            result.append(prefix + ("└─" if last else "├─") + child.name.upper())
            if paths is not None:
                paths.append(child)
            if saved:
                saved.restore()
                looking_for(vm, whole_path(vm, result, len(result)), 12)
            visit(child, prefix + ("  " if last else "│ "))

    try:
        visit(host_path(vm, location), connector or "")
    finally:
        if saved:
            saved.restore()


def scan_path(vm, location, indent=None, connector=None):
    directory_tree(vm, location, connector, vm.memvar("PATHLIST").value)


def get_pathes(vm, location=None, *, paths=None):
    directory = host_path(vm, location).absolute() if location else vm.directories.start or Path.cwd()
    if os.name == "nt" and location and Path(location).drive:
        directory = Path(directory.anchor)
    root = str(directory)
    if not root.endswith(os.sep):
        root += os.sep
    result = [root]
    if paths is not None:
        paths.append(directory)
    cell = vm.find_memvar("PATHLIST")
    if cell is not None:
        cell.value = result
    directory_tree(vm, root, "", result, paths)
    return result


def selected_path(directory, name):
    if name in (".", ".."):
        return (directory / name).resolve()
    # DIRECTORY supplies DOS capitals, including on case-insensitive host volumes.
    # Recover the entry's stored spelling before handing its path to the application.
    matches = [child for child in directory.iterdir() if child.name.upper() == name.upper()]
    if len(matches) == 1:
        return matches[0]
    return FilePaths.native(str(directory / name))


def get_file(vm, top=None, left=None, bottom=None, right=None, mask=None):
    from .tpc import shadow_box, snapshot

    screen = vm.terminal
    top = 3 if top is None else int(top)
    left = 3 if left is None else int(left)
    bottom = min(screen.row_count - 1, top + 10 if bottom is None or bottom > top else int(bottom))
    right = min(screen.column_count - 1, left + 13 if right is None else int(right))
    directory = Path.cwd()
    while True:
        entries = vm.file_search.directory(str(directory / (mask or "*.*")), "D")
        if not entries:
            return "?"
        entries = sorted((("D", name.upper()) if "D" in attr else ("F", name.lower()))
                         for name, _, _, _, attr in entries)
        labels = []
        for index, (_, name) in enumerate(entries):
            stem, dot, ext = name.partition(".")
            labels.append(stem[:8].ljust(8) + " " + ext if index >= 2 and dot else name)
        letters = drives(vm)
        labels.extend(f"[{letter}:]" for letter in letters)
        saved = snapshot(screen, top, left, bottom + 1, right + 2)
        try:
            shadow_box(screen, (top, left, bottom, right))
            screen.last_key = 0
            with vm.keys.input_mode(1):
                choice = achoice(screen, vm.evaluate_macro, vm.invoke, top + 1, left + 1,
                                 bottom - 1, right - 1, labels)
        finally:
            saved.restore()
        if not choice:
            if screen.last_key in (4, 19):
                continue
            return "*"
        if choice > len(entries):
            letter = letters[choice - len(entries) - 1]
            drive = tool_system.disk_path(letter)
            if drive and drive.is_dir():
                directory = drive
        else:
            kind, name = entries[choice - 1]
            selected = selected_path(directory, name)
            if kind == "F":
                return str(selected)
            directory = selected


def selection_header(vm, path, items, item):
    screen = vm.terminal
    if item and items and items[int(item) - 1] != "Dateien ?":
        row = max(0, int((screen.row_count - 21) / 2)) + 2
        if row < screen.row_count and screen.column_count > 49:
            screen.write(row, 22, items[int(item) - 1].replace(" ", "")[:12].ljust(12), 0x70)
            screen.write(row, 49, path[:5] + "..." + path[-14:] if len(path) > 22 else path.ljust(22), 0x70)
    return {13: 1, 4: 0, 19: 0, 27: 0}.get(screen.last_key, 2)


def file_select_callback(vm, mode=None, item=None, relrow=None):
    return selection_header(vm, vm.memvar("_PFAD").value, vm.memvar("DATEIEN").value, item)


def file_select(vm, mask=None):
    screen = vm.terminal
    saved = ScreenSnapshot(screen)
    directory = Path.cwd()
    directories = []
    path_list = get_pathes(vm, paths=directories)
    volumes = media(vm)
    panel = 0
    offset = max(0, int((screen.row_count - 21) / 2))
    bounds = ((9, 20), (26, 55), (61, 68))
    try:
        screen.set_color("W+/W,W+/R")
        if screen.column_count >= 75 and offset + 19 < screen.row_count:
            color_window(screen, offset + 2, 7, offset + 19, 74, "W/N")
            for row in range(offset + 1, offset + 19):
                screen.write(row, 5, " " * 68)
            screen.write(offset + 2, 8, "Dateiauswahl:               Verzeichnis:")
            screen.write(offset + 4, 11, "Dateien                Verzeichnisse              Laufwerk")
            for left, right in bounds:
                screen.box_rectangle(offset + 5, left - 2, offset + 17, right + 2, SINGLE_FRAME, " ", None)
        while True:
            path = str(directory)
            if not path.endswith(os.sep):
                path += os.sep
            names = matching_files(vm, path, mask)
            files = format_files(names) or ["Dateien ?"]
            lists = (files, path_list, volumes)
            for (left, right), labels in zip(bounds, lists):
                if left >= screen.column_count:
                    continue
                width = right - left + 1
                for index in range(min(11, max(0, screen.row_count - offset - 6))):
                    label = labels[index] if index < len(labels) else ""
                    screen.write(offset + 6 + index, left, label[:width].ljust(width))
            if panel == 0:
                selection_header(vm, path, files, 1)
            left, right = bounds[panel]

            def on_choice(name, args):
                return selection_header(vm, path, files, args[1])

            screen.last_key = 0
            with vm.keys.input_mode(1):
                choice = achoice(screen, vm.evaluate_macro, on_choice, offset + 6, left, offset + 16, right,
                                 lists[panel], None, "FSELDATACF" if panel == 0 else None)
            key = screen.last_key
            if key in (4, 19):
                direction = 1 if key == 4 else -1
                panel = (panel + direction) % 3
                if panel == 2 and not volumes:
                    panel = (panel + direction) % 3
            elif not choice:
                return ""
            elif panel == 0:
                if files[choice - 1] == "Dateien ?":
                    vm.oop_wait_for_key("Es sind keine auswählbaren Dateien vorhanden ...")
                else:
                    # Keep the host file name, including its original spelling and long extension.
                    return str(selected_path(directory, names[choice - 1]))
            elif panel == 1:
                directory = directories[choice - 1]
            else:
                directory = tool_system.disk_path(volumes[choice - 1][3])
                directories = []
                path_list = get_pathes(vm, str(directory), paths=directories)
    finally:
        saved.restore()


TPC_FILES = {
    "GETFILE": get_file, "LAUFWERKE": drives, "ISDBF": is_dbf, "KINDOFFILE": kind_of_file,
    "PATHVALID": path_valid, "PICKFIELD": pick_field, "FILESELECT": file_select, "GETMEDIA": media,
    "GETPATHES": get_pathes, "GETFILES": get_files, "FSELDATACF": file_select_callback,
    "WHOLEPATH": whole_path, "SCANPATH": scan_path, "LOOKING4": looking_for,
}
