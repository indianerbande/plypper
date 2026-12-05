"""Standard-stream and device output from CA-Clipper's CLIPPER.LIB."""

import sys

from .numeric import NUMERIC_TYPES
from .terminal import color_attribute
from .text_panel import TextPanelTerminal


def printed_value(vm, value, *, device=False):
    kind = vm.valtype(value)
    if kind == "L" and device:
        return "T" if value else "F"
    if kind in ("C", "M", "N", "D", "L", "U"):
        return vm.display_value(value)
    return ""


def standard_output(vm, *values, error=False):
    text = " ".join(printed_value(vm, value) for value in values)
    if not text:
        return None
    panel = isinstance(vm.terminal, TextPanelTerminal)
    if panel and not error:
        # The panel's stdout carries JSON frames, so its console is the text grid.
        vm.terminal.output(text)
    else:
        stream = sys.stderr if error else sys.stdout
        if stream is not None:
            if not panel and not stream.isatty() and hasattr(stream, "buffer"):
                stream.flush()
                stream.buffer.write(text.encode("cp437", "replace"))
                stream.buffer.flush()
            else:
                stream.write(text)
                stream.flush()


def device_position(vm, row=None, column=None, *_):
    if type(row) in NUMERIC_TYPES and type(column) in NUMERIC_TYPES:
        if vm.printer.device == "PRINTER":
            vm.printer.put(int(row), int(column), "")
        else:
            vm.terminal.cursor(int(row), int(column))
    return row


def device_text(vm, text, color):
    if vm.printer.device == "PRINTER":
        if text:
            printer = vm.printer
            printer.write(text.encode("cp437"))
            printer.col += len(text)
        return None

    screen_text(vm.terminal, text, color)


def screen_text(screen, text, color):
    attribute = None
    if isinstance(color, str) and color:
        attribute = color_attribute(color.partition(",")[0])
    row, column = screen.row, screen.col
    if text:
        if 0 <= row < screen.row_count and 0 <= column < screen.column_count:
            screen.write(row, column, text, attribute)
        screen.cursor(row, column + len(text))
    if attribute is not None:
        screen.color_select(0)


def device_output(vm, *values):
    if values:
        value = values[0]
        color = values[1] if len(values) >= 2 else None
        return device_text(vm, printed_value(vm, value, device=True), color)
    return None


def device_picture(vm, value=None, picture=None, color=None, *_):
    if isinstance(picture, str) and vm.valtype(value) in ("C", "M", "N", "D", "L"):
        text = vm.transform(value, picture) if picture else printed_value(vm, value, device=True)
        return device_text(vm, text, color)
    return None


def display_output(vm, *values):
    if values:
        color = values[1] if len(values) >= 2 else None
        screen_text(vm.terminal, printed_value(vm, values[0], device=True), color)


def display_at(vm, row=None, column=None, *values):
    row = int(row) if type(row) in NUMERIC_TYPES else 0
    column = int(column) if type(column) in NUMERIC_TYPES else 0
    vm.terminal.cursor(row, column)
    display_output(vm, *values)


def alert(vm, message=None, options=None, color=None, *_):
    if not isinstance(message, str) or not message:
        return None

    screen = vm.terminal
    choices = options[:4] if isinstance(options, list) and options else ["Ok"]
    labels = [choice.strip() if isinstance(choice, str) else "" for choice in choices]
    inner_limit = max(1, screen.column_count - 4)
    label_limit = max(0, (inner_limit - len(labels) + 1) // len(labels) - 2)
    buttons = [f"[{label[:label_limit]}]" for label in labels]
    message_rows = [line[:inner_limit] for line in message.split(";")[:max(1, screen.row_count - 4)]]
    button_text = " ".join(buttons)
    width = min(screen.column_count, max(len(button_text), *(len(line) for line in message_rows)) + 4)
    height = min(screen.row_count, len(message_rows) + 4)
    top = (screen.row_count - height) // 2
    left = (screen.column_count - width) // 2
    bounds = top, left, top + height - 1, left + width - 1
    snapshot = screen.save(*bounds)
    cursor = screen.row, screen.col
    saved_cursor, last_row = screen.saved_cursor, screen.last_row
    previous_style, previous_depth = screen.cursor_style, screen.display_depth
    normal = color_attribute(color.partition(",")[0]) if isinstance(color, str) and color else screen.standard
    selected_color = screen.enhanced
    if selected_color == normal:
        selected_color = ((normal & 7) << 4) | ((normal >> 4) & 7)

    screen.keyboard("")
    screen.display_depth = 0
    try:
        screen.set_cursor_style(0)
        screen.begin_display()
        screen.box_rectangle(*bounds, "┌─┐│┘─└│", " ", normal)
        for row, line in enumerate(message_rows[:max(0, height - 2)], top + 1):
            screen.write(row, left + (width - len(line)) // 2, line, normal)
        screen.end_display()

        selection = 0
        while True:
            column = left + max(0, (width - len(button_text)) // 2)
            screen.begin_display()
            for index, button in enumerate(buttons):
                if column >= screen.column_count:
                    break
                screen.write(max(top, top + height - 2), column, button,
                             selected_color if index == selection else normal)
                column += len(button) + 1
            screen.end_display()
            key = vm.inkey(0, 128)
            if key in (13, 32):
                return selection + 1
            if key == 27:
                return 0
            if key in (4, 9):
                selection = (selection + 1) % len(buttons)
            elif key in (19, 271):
                selection = (selection - 1) % len(buttons)
            elif 0 < key < 256:
                letter = bytes((key,)).decode("cp437").upper()
                for index, label in enumerate(labels):
                    if label[:1].upper() == letter:
                        return index + 1
    finally:
        screen.display_depth = 0
        screen.begin_display()
        try:
            screen.saved_cursor = cursor
            screen.restore_screen(*bounds, snapshot)
            screen.last_row = last_row
            screen.saved_cursor = saved_cursor
            screen.set_cursor_style(previous_style)
        finally:
            screen.end_display()
            screen.display_depth = previous_depth
