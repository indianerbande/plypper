"""Runtime services used by the DIO Clipper modules."""

from functools import partial
from textwrap import wrap

from .dates import ClipperDate
from .memoedit import split_lines
from .numeric import FormattedNumber, NUMERIC_TYPES
from .terminal import color_attribute
from .tool_printer import print_ready
from .tool_sound import sound


NATION = (
    "Database Files    # Records    Last Update     Size", "Do you want more samples?", "Page No.",
    "** Subtotal **", "* Subsubtotal *", "*** Total ***", "Ins", "   ", "Invalid date", "Range: ", " - ", "Y/N",
)


def close_area(vm):
    area = vm.work_areas.current
    result = None
    if area.dirty and area.driver == "DBFNTX" and area.indexes and area.has_record():
        key = area.indexes[-1].key
        record = area.table.records[area.recno() - 1]
        if key.field is not None:
            result = area.table.field_value(key.field, record[key.field.span])
        else:
            result = key.evaluate(area.table, record, area.recno())
    vm.work_areas.close_area()
    return result


def field_arrays(vm, *targets):
    structure = vm.work_areas.current.structure()
    count = 0
    for column, target in enumerate(targets[:4]):
        if isinstance(target, list):
            count = min(len(structure), len(target))
            target[:count] = [row[column] for row in structure[:count]]
    return count


def descend(vm, value):
    if isinstance(value, str):
        return bytes((-c) % 256 for c in value.encode("cp437")).decode("cp437")
    if type(value) is bool:
        return not value
    if isinstance(value, ClipperDate):
        return 5231808 - value.julian
    if type(value) in NUMERIC_TYPES:
        return FormattedNumber(-value, vm.set_option(3))


def proc_info(vm, depth=0, *, field):
    if 0 <= depth < len(vm.error_frames):
        return vm.error_frames[-1 - int(depth)][field]
    return 0 if field else ""


def read_var(vm, name=None):
    old = getattr(vm, "dio_read_var", "")
    if isinstance(name, str):
        vm.dio_read_var = name
    return old


def next_key(vm):
    terminal = vm.terminal
    terminal.pump_bios()
    if not terminal.injected_keys and terminal.key_available():
        event = next(terminal.physical_keys(), None)
        if event is not None:
            terminal.injected_keys.append(event)
    return terminal.injected_keys[0][1] if terminal.injected_keys else 0


def memo_count(vm, text, width=79, tab=4, word_wrap=True):
    width = max(1, int(width))
    total = 0
    for line in split_lines(text):
        expanded = line.text.expandtabs(int(tab))
        if word_wrap:
            lines = wrap(expanded, width, break_on_hyphens=False, replace_whitespace=False, drop_whitespace=False)
            total += max(1, len(lines))
        else:
            total += max(1, (len(expanded) + width - 1) // width)
    return total


def stuff(vm, text, start, count, insertion):
    offset = max(0, int(start) - 1)
    return text[:offset] + insertion + text[offset + max(0, int(count)):]


def tone(vm, frequency, duration):
    sound(vm.terminal.display, frequency, duration, True)


def display_out(vm, value, color=None):
    t = vm.terminal
    t.write(t.row, t.col, vm.display_value(value), color_attribute(color) if color else None)


DIO_RUNTIME = {
    "DBCLOSEAREA": close_area, "AFIELDS": field_arrays, "FCOUNT": lambda vm: len(vm.work_areas.current.structure()),
    "BLISERNUM": lambda vm: "", "DESCEND": descend, "DISPOUT": display_out,
    "ISALPHA": lambda vm, s: isinstance(s, str) and s[:1].isascii() and s[:1].isalpha(),
    "ISDIGIT": lambda vm, s: isinstance(s, str) and s[:1].isascii() and s[:1].isdigit(),
    "ISCOLOR": lambda vm: vm.terminal.get_dos_mode() != 7, "ISPRINTER": print_ready,
    "NATIONMSG": lambda vm, n: NATION[int(n)-1] if 1 <= n <= len(NATION) else "",
    "PCOL": lambda vm: vm.printer.col, "PROW": lambda vm: vm.printer.row,
    "PROCLINE": partial(proc_info, field=1), "PROCNAME": partial(proc_info, field=0),
    "READVAR": read_var, "STUFF": stuff, "MLCOUNT": memo_count, "NEXTKEY": next_key,
    "TONE": tone,
}
