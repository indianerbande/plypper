"""TPC profile files, mail merge, DOS messages and JoMod transfer packets."""

from decimal import Decimal
from pathlib import PureWindowsPath

from .clipper_tools import checksum, pos_delete, pos_insert
from .file_io import binary_to_integer, integer_to_binary, rename_file
from .locking import TableLockedError
from .memoedit import HARD_BREAK, SOFT_BREAK, split_lines
from .storage import FilePaths
from .tool_conversions import com_crc


def packet_number(block, offset):
    return binary_to_integer(block[offset:offset + 4], 4, signed=True)


def trailer_number(block, distance):
    # The PRG passes LEN(block) - distance to SUBSTR. In a short packet
    # zero starts at the first byte and negative positions count from the end.
    start = len(block) - distance
    offset = max(0, len(block) + start) if start < 0 else max(0, start - 1)
    return packet_number(block, offset)


def packet_create(vm, kind, size, info, number, data):
    header = ("\x03" + vm.case_text(kind[:4].ljust(4), True) + integer_to_binary(size, 4)
              + info[:12].ljust(12) + integer_to_binary(len(data), 4) + integer_to_binary(number, 4))
    return (header + data + integer_to_binary(checksum(data), 4)
            + integer_to_binary(com_crc(header + data), 4) + "\x02")


def check_packet(vm, block, mode=1):
    data = block[29:29 + max(0, packet_number(block, 21))]
    stored_crc = trailer_number(block, 4)
    stored_checksum = trailer_number(block, 8)
    crc = com_crc(block[:29] + data)
    total = checksum(data)
    valid = (mode == 2 or crc == stored_crc) and (mode not in (2, 3) or total == stored_checksum)
    # DOS assigns these dynamically scoped variables, then returns its unchanged local flag.
    for name, value in (("CRC_STR", stored_crc), ("CRC_BER", crc), ("CHK_STR", stored_checksum),
                        ("CHK_BER", total), ("CHECKED", valid)):
        cell = vm.find_memvar(name)
        if cell is not None:
            cell.value = value
    return True


def packet_count(vm, block):
    length = packet_number(block, 21)
    return Decimal(packet_number(block, 5)) / length if length else -1


def memo_lines(text):
    result = []
    for line in split_lines(text.replace(SOFT_BREAK, "")):
        if not (line.text or line.ending):
            continue
        rest = line.text.expandtabs(4)
        while len(rest) > 79:
            split = rest.rfind(" ", 0, 80) + 1 or 79
            result.append(rest[:split].rstrip(" "))
            rest = rest[split:]
        result.append(rest.rstrip(" "))
    return result


def edit_lines(text, index, addition=None):
    if text is None or index is None:
        return ""
    index = int(index)
    lines = memo_lines(text)

    def line(number):
        return lines[number - 1] if 1 <= number <= len(lines) else ""

    if addition is None:
        result = [line(i) for i in range(1, index)]
    else:
        result = [line(i) for i in range(1, index + 1)] + [addition]
    result.extend(line(i) for i in range(index + 1, len(lines) + 1))
    return "".join(item + HARD_BREAK for item in result)


def delete_ext(vm, name=None):
    return ("NIL" if name is None else name).partition(".")[0]


def save_ini(vm, name, content):
    path = FilePaths.native(name)
    if path.is_file():
        rename_file(path, FilePaths.native(delete_ext(vm, name) + ".BAK"))
    previous, vm.current_routine = vm.current_routine, "SAVEINI"
    try:
        vm.invoke("FORUPDATE", [])
    finally:
        vm.current_routine = previous
    return vm.memo_write(name, content)


def ini_exists(vm, extension=None):
    name = delete_ext(vm, PureWindowsPath(vm.exe_name()).name) + "." + ("INI" if extension is None else extension)
    return vm.invoke("FILE", [name])


def trans_db(vm, text=None, record=None, name=None, *, reference=None):
    vm.dates.set_style("GERMAN")
    vm.dates.set_century(True)
    if text is None:
        return "NoText"
    if record is None:
        return "NoRecord"
    areas = vm.work_areas
    opened = areas.current.table is None
    if opened:
        if not name or not vm.invoke("FILE", [name]):
            return "NoDataBase"
        for attempt in range(10):
            try:
                areas.use(name=name, shared=False)
                break
            except TableLockedError:
                if attempt < 9:
                    vm.terminal.pause(500)
            except OSError:
                return "NetworkError"
        else:
            return "NetworkError"
    area = areas.current
    previous = area.recno()

    def substitute(token):
        kind, separator, argument = token.partition(":")
        if separator and kind.upper() == "DATUM":
            today = vm.dos_clock.date()
            if argument.upper().startswith("ALPHA"):
                return vm.invoke("DMY", [today, True])
            return vm.dates.render(today)
        if separator and kind.upper() == "FELD":
            field = area.field_pos(argument)
            if not field:
                return f"({argument}:Feld nicht gefunden)"
            value = area.field_get(field)
            datatype = area.table.fields[field - 1].kind
            if datatype == "D":
                return vm.dates.render(value)
            if datatype == "N":
                return vm.str(value).strip()
            if datatype == "L":
                return "T" if value else "F"
            return value.strip(" ") if datatype == "C" else "?"
        return "(" + token + ")"

    try:
        area.go_to(record)
        # TPC pairs the nth opening brace with the nth closing brace. It
        # locates them again after inserting the field values, which matters
        # for nested braces and values containing brace characters.
        occurrences = range(1, text.count("{") + 1)
        at = vm.tools_search.at_num
        replacements = []
        for n in occurrences:
            left, right = at("{", text, n), at("}", text, n)
            token = text[left:right - 1] if right >= left else ""
            replacements.append(substitute(token))
        result = text
        for n, replacement in enumerate(replacements, 1):
            result = pos_insert(result, replacement, at("{", result, n))
        for n in occurrences:
            left, right = at("{", result, n), at("}", result, n)
            end = right if right >= left else len(result) + 1
            result = pos_delete(result, left + 1, end - left - 1)
        result = result.replace("{", "").replace("}", "")
        if reference is not None:
            reference.value = result
        return result
    finally:
        if opened:
            areas.close_area()
        else:
            area.go_to(previous)


def upright(vm, text=None):
    text = "" if text is None else text
    return vm.case_text(text[:1], True) + vm.case_text(text[1:], False)


def dos_error_name(vm, number=None):
    if number in range(1, 100):
        return DOS_MESSAGES.get(number, "(Reserviert)")
    return ""


# These object-module entry procedures return NIL when called directly.
MODULES = ("FILES", "NETZWERK", "RSC", "RSC2", "SAA", "TABEDIT", "TOOLS", "TABELLE", "GET",
           "PROFILE", "SERFUNC", "DFUTOOL", "SECURITY", "DOSERRN", "BIGLETTR", "DBTOOL")

TPC_DATA = {
    **dict.fromkeys(MODULES, lambda vm: None),
    "UPRIGHT": upright,
    "DELEXT": delete_ext,
    "EXTENSION": lambda vm, name=None: ("NIL" if name is None else name).partition(".")[2],
    "CHECKPRN": lambda vm, port=1: None,  # The virtual printer reports no hardware errors.
    "DOSERRNAME": dos_error_name,
    "JMB_CRT": packet_create,
    "JMB_XPECT": packet_count,
    "IS_JMB": lambda vm, b: b.startswith("\x03") and b.endswith("\x02") and len(b) == 38 + packet_number(b, 21),
    "JMB_TYPE": lambda vm, b: b[1:5].strip(" "),
    "JMB_INFO": lambda vm, b: b[9:21].strip(" "),
    "JMB_DATSIZ": lambda vm, b: packet_number(b, 21),
    "JMB_ORGSIZ": lambda vm, b: packet_number(b, 5),
    "JMB_BLKNUM": lambda vm, b: packet_number(b, 25),
    "JMB_DATA": lambda vm, b: b[29:29 + max(0, packet_number(b, 21))],
    "JMB_HEAD": lambda vm, b: b[:29],
    "JMB_CHK": lambda vm, b: trailer_number(b, 8),
    "JMB_CRC": lambda vm, b: trailer_number(b, 4),
    "JMB_CHECK": check_packet,
    "LOADINI": lambda vm, name=None: vm.memo_read(name),
    "SAVEINI": save_ini,
    "INIFILE": ini_exists,
    "PROFILEPUT": lambda vm, *args: None,
    "ADDLINE": lambda vm, text=None, after=None, new=None: edit_lines(text, after, new) if new is not None else "",
    "DELLINE": lambda vm, text=None, index=None: edit_lines(text, index),
    "CHANGELINE": lambda vm, text=None, index=None, new=None: (
        edit_lines(edit_lines(text, index, new), index) if text is not None and new is not None else ""),
    "TRANSDB": trans_db,
}


DOS_MESSAGES = {
    1: "Function number invalid",
    2: "File not found",
    3: "Path not found",
    4: "Too many open files",
    5: "Access denied",
    6: "Invalid handle",
    7: "Memory control block destroyed",
    8: "Insufficient memory",
    9: "Memory block adress invalid",
    10: "Environment invalid",
    11: "Format invalid",
    12: "Access code invalid",
    13: "Data invalid",
    14: "(Reserved)",
    15: "Invalid drive",
    16: "Attempted to remove current directory",
    17: "Not same device",
    18: "No more files",
    19: "Disk write-protected",
    20: "Unknown unit",
    21: "Drive not ready",
    22: "Unknown command",
    23: "Data error (CRC)",
    24: "Bad request structure length",
    25: "Seek error",
    26: "Unknown media type",
    27: "Sector not found",
    28: "Printer out of paper",
    29: "Write fault",
    30: "Read fault",
    31: "General failure",
    32: "Sharing violation",
    33: "Lock violation",
    34: "Disk change invalid",
    35: "FCB unavailable",
    36: "Sharing buffer overflow",
    50: "Network request not supported",
    51: "Remote computer not listening",
    52: "Duplicate name on Network",
    53: "Network name not found",
    54: "Network busy",
    55: "Network device no longer exists",
    56: "Network BIOS command limit exceeded",
    57: "Network adapter hardware error",
    58: "Incorrect response from network",
    59: "Unexpected network error",
    60: "Incompatible remote adapter",
    61: "Print queue full",
    62: "Not enough space to print file",
    63: "Print file was cancelled",
    64: "Network name was deleted",
    65: "Network: Access denied",
    66: "Network device type incorrect",
    67: "Network name not found",
    68: "Network name limit exceeded",
    69: "Network BIOS session limit exceeded",
    70: "Sharing temporarily paused",
    71: "Network request not accepted",
    72: "Print/disk redirection paused",
    80: "File exists",
    82: "Cannot make directory",
    83: "Fail on INT 24h",
    84: "Too many redirections",
    85: "Duplicate redirection",
    86: "Invalid password",
    87: "Invalid parameter",
    88: "Network data fault",
    89: "Function not supported by network",
    90: "Required system component not installed",
}
