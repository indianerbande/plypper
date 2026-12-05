"""Clipper-facing mouse state from the BASECLS mouse driver."""

from collections import deque
from dataclasses import dataclass, field
from functools import partial

from .numeric import NUMERIC_TYPES
from .oop_system import argument


@dataclass
class BaseMouse:
    present: bool = False
    row: int = 0
    col: int = 0
    last_row: int = -1
    last_col: int = -1
    visible: bool = False
    buttons: int = 0
    tracking_buttons: bool = False
    queue_events: bool = True
    pointer_cell: tuple[int, int] | None = None
    events: deque = field(default_factory=deque)

    def center(self, terminal):
        self.row = terminal.row_count // 2
        self.col = terminal.column_count // 2

    def initialise(self, terminal):
        self.center(terminal)
        self.last_row = self.last_col = 0
        self.visible = False
        self.buttons = 0
        self.tracking_buttons = False
        self.queue_events = True
        self.events.clear()


def enable_driver(vm, *_):
    mouse = vm.basecls_mouse
    if not mouse.present:
        mouse.present = True
        mouse.initialise(vm.terminal)
        vm.terminal.text_pointer_handler = partial(mouse_record_pointer, vm)
        vm.terminal.text_pointer_visibility(False)


def reset_driver(vm, *_):
    mouse = vm.basecls_mouse
    if mouse.present:
        mouse.initialise(vm.terminal)
        vm.terminal.text_pointer_visibility(False)


def mouse_read(vm, *_, field):
    vm.terminal.poll_text_pointer()
    return getattr(vm.basecls_mouse, field)


def mouse_button_count(vm, *_):
    return 3 if vm.basecls_mouse.present else 0


def mouse_buttons(vm, button=None, *_):
    vm.terminal.poll_text_pointer()
    buttons = vm.basecls_mouse.buttons
    button = argument(button)
    if type(button) in NUMERIC_TYPES and int(button):
        return int(bool(buttons & (1 if int(button) == 1 else 2)))
    return buttons


def mouse_position(vm, row=None, col=None, *_):
    from .runtime import Accessor, Cell

    vm.terminal.poll_text_pointer()
    mouse = vm.basecls_mouse
    if mouse.present:
        for reference, value in ((row, mouse.row), (col, mouse.col)):
            if isinstance(reference, (Accessor, Cell)):
                reference.assign(value)


def coordinate(value, count):
    value = argument(value)
    word = int(value) & 0xFFFF if type(value) in NUMERIC_TYPES else 0
    return min(word, count - 1)


def mouse_move(vm, row=None, col=None, *_):
    mouse = vm.basecls_mouse
    if mouse.present:
        mouse.row = coordinate(row, vm.terminal.row_count)
        mouse.col = coordinate(col, vm.terminal.column_count)


def mouse_show(vm, *_, visible):
    if vm.basecls_mouse.present:
        vm.basecls_mouse.visible = visible
        vm.terminal.text_pointer_visibility(visible)


def mouse_start(vm, *_):
    mouse = vm.basecls_mouse
    if mouse.present:
        mouse.tracking_buttons = True


def mouse_stop(vm, *_):
    mouse = vm.basecls_mouse
    if mouse.present:
        mouse.tracking_buttons = False
        mouse.center(vm.terminal)


def mouse_event_count(vm, *_):
    vm.terminal.poll_text_pointer()
    return len(vm.basecls_mouse.events)


def mouse_get_event(vm, *_):
    vm.terminal.poll_text_pointer()
    mouse = vm.basecls_mouse
    if not mouse.events:
        return 0
    event, mouse.last_row, mouse.last_col = mouse.events.popleft()
    return event


def mouse_record_pointer(vm, pointer):
    mouse = vm.basecls_mouse
    if not mouse.present:
        return
    row = coordinate(pointer.y // 8, vm.terminal.row_count)
    col = coordinate(pointer.x // 8, vm.terminal.column_count)
    # A click at the unchanged host position leaves a programmatic DOS mouse move intact.
    if mouse.pointer_cell != (row, col):
        mouse.pointer_cell = (row, col)
        mouse.row, mouse.col = row, col

    changed = mouse.buttons ^ pointer.buttons
    mouse.buttons = pointer.buttons
    if not mouse.tracking_buttons or not mouse.queue_events:
        return
    event = 0
    for button, press in ((1, 2), (2, 8)):
        if changed & button:
            event |= press if pointer.buttons & button else press << 1
    if event:
        mouse.events.append((event, mouse.row, mouse.col))


def mouse_queue(vm, enabled=None, *_):
    enabled = argument(enabled, 0)
    if type(enabled) in NUMERIC_TYPES and enabled in (0, 1):
        vm.basecls_mouse.queue_events = bool(enabled)


def native_mouse_start(vm, *_):
    mouse_start(vm)
    return 0


def native_mouse_stop(vm, *_):
    mouse_stop(vm)
    return 0


def mouse_no_operation(vm, *_):
    # These entry points in this archive call the NIL-return routine without performing a BIOS operation.
    return None


MOUSE_FUNCTIONS = {
    "CHYDALE_MO": enable_driver,
    "MOUPRESENT": partial(mouse_read, field="present"),
    "MOU": mouse_button_count,
    "MOUBUTTONS": mouse_buttons,
    "MOUROW": partial(mouse_read, field="last_row"),
    "MOUCOL": partial(mouse_read, field="last_col"),
    "MOUGETPOSI": mouse_position,
    "MOUSETPOSI": mouse_move,
    "MOUSHOW": partial(mouse_show, visible=True),
    "MOUHIDE": partial(mouse_show, visible=False),
    "MOUVISIBLE": partial(mouse_read, field="visible"),
    "MOUINITIAL": reset_driver,
    "MOUSTART": mouse_start,
    "MOUSTOP": mouse_stop,
    "MOUEVENT": mouse_queue,
    "MOUNUMEVEN": mouse_event_count,
    "MOUGETEVEN": mouse_get_event,
}

_NATIVE_MOUSE_ALIASES = {
    "MOU_PRESEN": "MOUPRESENT", "MOU_NUMBUT": "MOU", "MOU_BUTTON": "MOUBUTTONS",
    "MOU_ROW": "MOUROW", "MOU_COL": "MOUCOL", "MOU_GETPOS": "MOUGETPOSI", "MOU_SETPOS": "MOUSETPOSI",
    "MOU_SHOW": "MOUSHOW", "MOU_HIDE": "MOUHIDE", "MOU_VISIBL": "MOUVISIBLE", "MOU_INITIA": "MOUINITIAL",
    "MOU_EVENT": "MOUEVENT", "MOU_NUMEVE": "MOUNUMEVEN", "MOU_GETEVE": "MOUGETEVEN",
}
MOUSE_FUNCTIONS.update({native: MOUSE_FUNCTIONS[wrapper] for native, wrapper in _NATIVE_MOUSE_ALIASES.items()})
MOUSE_FUNCTIONS.update({
    "MOU_VERSIO": lambda vm, *_: 152,
    "MOU_START": native_mouse_start, "MOU_STOP": native_mouse_stop,
    "MOU_GETDOU": lambda vm, *_: 0,
    **dict.fromkeys(("MOU_GETPRE", "MOU_GETREL", "MOU_GETMOT", "MOU_GETMIC", "MOU_SETMIC", "MOU_SETWIN",
                    "MOU_SETCUR", "MOU_SETGCU", "MOU_LOWLEV", "MOU_CONDOF", "MOU_SETDOU"),
                    mouse_no_operation),
})
