"""Tools 3 printing through the file-backed Clipper printer (one logical LPT)."""

import os

from .file_io import dos_error_code
from .numeric import NUMERIC_TYPES
from .storage import data_path


def port_number(value):
    return int(value) if type(value) in NUMERIC_TYPES else 1


def print_ready(vm, port=1):
    return port_number(port) in (0, 1)


def print_send(vm, data="", port=1):
    if type(data) in NUMERIC_TYPES:
        content = bytes([int(data) & 255])
    elif isinstance(data, str):
        content = data.encode("cp437")
    else:
        return 0
    if not print_ready(vm, port):
        return len(content)
    try:
        if content:
            vm.printer.write_port(content)
    except OSError:
        return len(content)
    return 0


def print_file(vm, name=None, preserve=False):
    if not isinstance(name, str) or not name:
        return False
    path = data_path(name.replace("\\", "/"), "")
    try:
        with path.open("rb") as source:
            remaining = os.fstat(source.fileno()).st_size
            while remaining and (chunk := source.read(min(remaining, 16384))):
                remaining -= len(chunk)
                if preserve is not True:
                    chunk = chunk.replace(b"\x8a", b"\n").replace(b"\x8d", b"\r")
                vm.printer.write(chunk)
    except OSError as exc:
        vm.tools_settings.record_error(dos_error_code(exc))
        return False
    vm.tools_settings.record_error(0)
    return True


def set_printer_table(vm, start=None, replacement=None):
    if isinstance(start, str) and len(start) == 1:
        start = start[0].encode("cp437")[0]
    if (type(start) not in NUMERIC_TYPES or not isinstance(replacement, str) or not replacement
            or not 0 <= int(start) <= 256 - len(replacement)):
        vm.printer.translation = None
        return False
    start = int(start)
    table = bytearray(vm.printer.translation or bytes(range(256)))
    table[start:start + len(replacement)] = replacement.encode("cp437")
    vm.printer.translation = bytes(table)
    return True


def set_bios(vm, port=0, repeat=None):
    vm.printer.bios = type(port) in NUMERIC_TYPES and int(port) == 1
    return vm.printer.bios


def set_print_screen(vm, port=None, replacement=32):
    if type(port) not in NUMERIC_TYPES or not 1 <= int(port) <= 3:
        vm.printer.screen_port = 1
        vm.printer.screen_replace = None
        return False
    if isinstance(replacement, str):
        replacement = replacement.encode("cp437")[0] if replacement else 32
    vm.printer.screen_port = int(port)
    vm.printer.screen_replace = int(replacement) & 255 if type(replacement) in NUMERIC_TYPES else 32
    return True


def print_screen(vm):
    rows, _ = vm.terminal.composed_screen()
    substitute = vm.printer.screen_replace
    table = bytes(range(256)) if substitute is None else bytes([substitute]) * 32 + bytes(range(32, 256))
    for row in rows:
        line = "".join(row).encode("cp437").translate(table)
        if print_send(vm, (line + b"\r\n").decode("cp437"), vm.printer.screen_port):
            break
    return ""


PRINTER_FUNCTIONS = {
    "NUMPRINTER": lambda vm: 1,
    "PRINTREADY": print_ready,
    "PRINTSTAT": lambda vm, port=None: 0x90 if print_ready(vm, port) else 0x02,
    "PRINTSEND": print_send,
    "PRINTFILE": print_file,
    "FILEPRINT": print_file,
    "PRINTERROR": lambda vm: vm.printer.error,
    "TOF": lambda vm: vm.printer.row == vm.printer.col == 0,
    "SETPBIOS": set_bios,
    "SETPXLAT": set_printer_table,
    "GETPXLAT": lambda vm: (vm.printer.translation or b"").decode("cp437"),
    "PRINTSCR": print_screen,
    "PRINTSCRX": set_print_screen,
    # DOS PRINT.EXE is a resident service. File capture runs synchronously.
    "SPOOLACTIV": lambda vm: False,
    "SPOOLADD": lambda vm, *args: False,
    "SPOOLCOUNT": lambda vm: 0,
    "SPOOLDEL": lambda vm, *args: False,
    "SPOOLENTRY": lambda vm, *args: "",
    "SPOOLFLUSH": lambda vm: False,
}
