"""GET editing, READ navigation, and text menus."""

from dataclasses import dataclass
from typing import TYPE_CHECKING
from copy import copy
from decimal import Decimal
import re

from .dates import ClipperDate, DATE_PARTS, DateSettings
from .listbox import ListBox, ListBoxEditor, listbox_colors
from .numeric import NUMERIC_TYPES, number_text, rounded_number
from .terminal import KEY_CODES

if TYPE_CHECKING:
    from .runtime import Accessor, Block, Cell


NEXT_FIELD = ("tab", "down")
PREVIOUS_FIELD = ("backtab", "up")
FINISH_CONTROL_READ = frozenset(KEY_CODES[key] for key in ("pageup", "pagedown", "ctrl-end"))


@dataclass
class Get:
    row: int
    col: int
    cell: "Cell | Accessor"
    picture: str | None
    valid: "Block | None"
    when: "Block | None" = None
    dates: DateSettings | None = None
    name: str = ""

    def __post_init__(self):
        self.numeric = type(self.cell.value) in NUMERIC_TYPES
        self.logical = type(self.cell.value) is bool
        self.date = isinstance(self.cell.value, ClipperDate)
        self.mask = None
        self.decimals = 0
        self.decimal_slot = None
        self.uppercase = self.picture == "@!"
        if self.numeric and isinstance(self.picture, str) and re.fullmatch(r"9+(?:\.9+)?", self.picture):
            self.width = len(self.picture)
            if "." in self.picture:
                self.mask = tuple(self.picture)
                self.decimal_slot = self.picture.index(".")
                self.decimals = self.width - self.decimal_slot - 1
                self.editable = tuple(i for i, char in enumerate(self.mask) if char == "9")
        elif self.logical and self.picture in (None, "Y", "L"):
            self.width = 1
        elif self.date and self.picture is None and self.dates is not None:
            self.width = len(self.dates.format)
            fixed = [None] * self.width
            for match in DATE_PARTS.finditer(self.dates.format):
                for position in range(match.start(), match.end()):
                    fixed[position] = "9"
            self.mask = tuple(char if char is not None else literal
                              for char, literal in zip(fixed, self.dates.format))
            self.editable = tuple(i for i, marker in enumerate(fixed) if marker is not None)
        elif isinstance(self.cell.value, str):
            if self.picture in (None, "@!"):
                self.width = len(self.cell.value)
            elif self.picture and not self.picture.startswith("@"):
                self.mask = tuple(self.picture)
                self.width = len(self.mask)
                self.editable = tuple(i for i, char in enumerate(self.mask) if char in "9ANX!#")
            else:
                raise ValueError("Unsupported character GET PICTURE")
        else:
            raise ValueError("Unsupported GET type or PICTURE")
        if self.mask is None:
            self.editable = tuple(range(self.width))
        if not self.editable:
            raise ValueError("GET requires at least one editable position")

    def display_value(self):
        if self.numeric:
            return number_text(self.cell.value, self.width, self.decimals)
        if self.logical:
            if self.picture == "Y":
                return "Y" if self.cell.value else "N"
            return "T" if self.cell.value else "F"
        if self.date:
            return self.dates.render(self.cell.value)
        text = self.cell.value[:self.width].ljust(self.width)
        if self.mask is not None:
            positions = set(self.editable)
            return "".join((upper_char(char) if marker == "!" else char) if index in positions else marker
                           for index, (marker, char) in enumerate(zip(self.mask, text)))
        if self.uppercase:
            return "".join(upper_char(char) for char in text)
        return text

    def input_char(self, char, position):
        if self.logical:
            char = char.upper()
            if char not in "TNYF":
                return None
            if self.picture == "Y":
                return "Y" if char in "TY" else "N"
            return "T" if char in "TY" else "F"
        if self.numeric:
            return char if char in "0123456789" or (position == 0 and char in "+-") else None
        if self.mask is not None:
            marker = self.mask[position]
            if marker == "9" and char not in "0123456789":
                return None
            if marker == "#" and char not in "0123456789 +-":
                return None
            if marker == "A" and not char.isalpha():
                return None
            if marker == "N" and not char.isalnum():
                return None
            if marker == "!":
                return upper_char(char)
        return upper_char(char) if self.uppercase else char


def upper_char(char):
    upper = char.upper()
    return upper if len(upper) == 1 and upper.encode("cp437", errors="ignore") else char


class Editor:
    def __init__(self, field):
        self.field = field
        self.original = field.cell.value
        self.reset()

    def reset(self):
        self.buffer = self.field.display_value()
        self.position = 0
        self.changed = False
        self.clear_on_digit = self.field.numeric

    def start_numeric_edit(self):
        if not self.clear_on_digit:
            return
        point = self.field.decimal_slot
        if point is None:
            self.buffer = " " * self.field.width
        else:
            self.buffer = " " * point + "." + " " * self.field.decimals
        self.clear_on_digit = False

    def paint(self, screen):
        field = self.field
        screen.write(field.row, field.col, self.buffer)
        screen.cursor(field.row, field.col + field.editable[self.position])

    def erase(self, position):
        chars = list(self.buffer)
        editable = self.field.editable
        for current, following in zip(editable[position:], editable[position + 1:]):
            chars[current] = chars[following]
        chars[editable[-1]] = " "
        self.buffer = "".join(chars)
        self.changed = True
        self.clear_on_digit = False

    def edit(self, key, *, insert=False):
        last = len(self.field.editable) - 1
        if key == "left":
            self.position = max(0, self.position - 1)
            self.clear_on_digit = False
        elif key == "right":
            self.position = min(last, self.position + 1)
            self.clear_on_digit = False
        elif key == "home":
            self.position = 0
        elif key == "end":
            text = "".join(self.buffer[index] for index in self.field.editable)
            self.position = min(last, len(text.rstrip(" ")))
            self.clear_on_digit = False
        elif key == "backspace" and self.position:
            self.position -= 1
            self.erase(self.position)
        elif key == "delete":
            self.erase(self.position)
        elif key == "." and self.field.decimal_slot is not None:
            self.start_numeric_edit()
            self.position = self.field.decimal_slot
        elif len(key) == 1 and key.isprintable():
            position = self.field.editable[self.position]
            key = self.field.input_char(key, position)
            if key is None:
                return False
            self.start_numeric_edit()
            full = self.position == last
            if insert:
                chars = list(self.buffer)
                editable = self.field.editable
                end = self.position
                while end < last and editable[end + 1] == editable[end] + 1:
                    end += 1
                for index in range(end, self.position, -1):
                    chars[editable[index]] = chars[editable[index - 1]]
                chars[position] = key
                self.buffer = "".join(chars)
            else:
                self.buffer = self.buffer[:position] + key + self.buffer[position + 1:]
            self.position = min(last, self.position + 1)
            self.changed = True
            return full
        return False

    def assign(self):
        field = self.field
        if field.numeric:
            text = self.buffer.replace(" ", "")
            value = Decimal(text) if any(char.isdigit() for char in text) else Decimal(0)
            field.cell.value = rounded_number(value, field.decimals) if field.decimals else int(value)
        elif field.logical:
            if self.buffer in ("T", "Y", "F", "N"):
                field.cell.value = self.buffer in ("T", "Y")
        elif field.date:
            value = field.dates.parse(self.buffer)
            if value.julian == 0 and any(self.buffer[index].isdigit() for index in field.editable):
                return False
            field.cell.value = value
        else:
            field.cell.value = self.buffer
        return True


class Form:
    def __init__(self, terminal, evaluate, dates, key_binding=None):
        self.terminal = terminal
        self.evaluate = evaluate
        self.key_binding = key_binding
        self.active_fields = None
        self.active_index = 0
        self.dates = dates
        self.gets = []
        self.updated = False
        self.confirm = False
        self.escape = True
        self.insert = False
        self.scoreboard = True
        self.prompts = []
        self.wrap_menu = False

    def prompt(self, row, col, text):
        if not isinstance(text, str):
            raise ValueError("PROMPT requires character text")
        self.terminal.write(row, col, text)
        self.prompts.append((row, col, text))

    def menu(self, initial):
        prompts, self.prompts = self.prompts, []
        if not prompts:
            return 0
        screen = self.terminal
        count = len(prompts)
        selection = max(1, min(count, initial)) if type(initial) in NUMERIC_TYPES else 1
        position = int(selection) - 1
        screen.write(*prompts[position], screen.enhanced)
        try:
            for _, code in screen.events():
                binding = self.key_binding(code) if self.key_binding is not None else None
                if binding is not None:
                    self.evaluate(binding)
                    continue
                if code in (3, 13, 18):
                    return selection
                if code == 27:
                    return 0
                if code in (4, 5, 19, 24):
                    following = position + (1 if code in (4, 24) else -1)
                    following = following % count if self.wrap_menu else max(0, min(count - 1, following))
                elif code in (1, 6):
                    following = 0 if code == 1 else count - 1
                elif 32 <= code <= 255:
                    key = bytes((code,)).decode("cp437").casefold()
                    for index, (_, _, text) in enumerate(prompts, 1):
                        if text.lstrip().casefold().startswith(key):
                            screen.write(*prompts[position], screen.standard)
                            screen.write(*prompts[index - 1], screen.enhanced)
                            return index
                    continue
                else:
                    continue
                if following != position:
                    screen.write(*prompts[position], screen.standard)
                    position = following
                    selection = position + 1
                    screen.write(*prompts[position], screen.enhanced)
            return 0
        finally:
            screen.cursor(screen.row_count - 2, 0)

    def edit(self, editor, key):
        if key == "insert":
            self.insert = not self.insert
            return False
        return editor.edit(key, insert=self.insert)

    def read_text(self, cell, row, col, say, prompt, *, secret=False):
        screen = self.terminal
        field_col = col + len(prompt)
        if not 0 <= row < screen.row_count or not 0 <= col < screen.column_count:
            return cell.value
        if not 0 < len(cell.value) <= screen.column_count - field_col:
            return cell.value
        field = Get(row, field_col, cell, None, None)
        editor = Editor(field)
        previous_cursor = screen.row, screen.col

        def paint(value, attribute):
            screen.write(row, field_col, "*" * len(value) if secret else value, attribute)

        if prompt:
            screen.write(row, col, prompt)
        try:
            while True:
                paint(editor.buffer, screen.enhanced)
                screen.cursor(row, field_col + editor.position)
                event = next(screen.events(), None)
                if event is None:
                    raise ValueError("GET input ended before Enter or Escape")
                key, code = event
                binding = self.key_binding(code) if self.key_binding is not None else None
                if binding is not None:
                    self.evaluate(binding)
                elif key == "esc" and self.escape:
                    break
                elif key in ("enter", *NEXT_FIELD, *PREVIOUS_FIELD) or (self.edit(editor, key) and not self.confirm):
                    editor.assign()
                    break
            paint(cell.value, screen.standard if say else screen.enhanced)
            return cell.value
        finally:
            screen.cursor(*previous_cursor)

    def add(self, fields, row, col, cell, picture, valid, when=None, name=""):
        field = Get(row, col, cell, picture, valid, when, copy(self.dates), name)
        if not 0 < field.width <= self.terminal.column_count - col:
            raise ValueError("GET field must fit on one screen row")
        self.terminal.write(row, col, field.display_value())
        fields.append(field)

    def add_listbox(self, fields, bounds, cell, items, valid, when, name, caption, color):
        field = ListBox(*bounds, cell, items, valid, when, name, caption, listbox_colors(self.terminal, color))
        position = field.selection(cell.value)
        field.scroll_to(position)
        field.paint(self.terminal, position)
        fields.append(field)

    def eligible_field(self, fields, start, step):
        stop = len(fields) if step == 1 else -1
        for position in range(start, stop, step):
            when = fields[position].when
            if when is None:
                return position
            result = self.evaluate(when)
            if type(result) is not bool:
                raise ValueError("GET WHEN must return a logical value")
            if result:
                return position
        return None

    def read(self, fields, *, save=False):
        previous = self.active_fields, self.active_index
        self.active_fields, self.active_index = fields, 0
        try:
            self.read_fields(fields, save)
        finally:
            self.active_fields, self.active_index = previous

    def read_fields(self, fields, save):
        self.updated = False
        has_listbox = any(isinstance(field, ListBox) for field in fields)
        position = self.eligible_field(fields, 0, 1)
        if position is None:
            if has_listbox:
                self.terminal.cursor(self.terminal.row_count - 2, 0)
            if not save:
                fields.clear()
            return
        self.active_index = position + 1
        screen = self.terminal

        def open_editor(field):
            return ListBoxEditor(field, screen) if isinstance(field, ListBox) else Editor(field)

        editor = open_editor(fields[position])
        try:
            editor.paint(screen)
            for key, code in screen.events():
                binding = self.key_binding(code) if self.key_binding is not None else None
                if binding is not None:
                    self.evaluate(binding)
                    editor.paint(screen)
                    continue
                listbox = isinstance(editor, ListBoxEditor)
                if key == "esc" and self.escape:
                    if listbox:
                        editor.assign()
                    else:
                        editor.field.cell.value = editor.original
                        editor.reset()
                        editor.paint(screen)
                    break
                finish = has_listbox and code in FINISH_CONTROL_READ
                if listbox:
                    if not finish and key not in ("tab", "backtab", "enter"):
                        editor.edit(code)
                        editor.paint(screen)
                        continue
                    self.updated = editor.assign() or self.updated
                    if not self.check_valid(editor.field):
                        editor.paint(screen)
                        continue
                else:
                    if not finish and key not in (*NEXT_FIELD, *PREVIOUS_FIELD, "enter"):
                        full = self.edit(editor, key)
                        editor.paint(screen)
                        if not full or self.confirm:
                            continue
                        key = "enter"
                    if not self.validate(editor):
                        continue
                if finish:
                    break
                step = -1 if key in PREVIOUS_FIELD else 1
                candidate = self.eligible_field(fields, position + step, step)
                if candidate is not None:
                    position = candidate
                elif key == "enter":
                    break
                elif listbox:
                    continue
                self.active_index = position + 1
                if listbox:
                    editor.close(screen)
                editor = open_editor(fields[position])
                editor.paint(screen)
            else:
                raise ValueError("READ ended before Enter or Escape")
        finally:
            if isinstance(editor, ListBoxEditor):
                editor.close(screen)
            if has_listbox:
                screen.cursor(screen.row_count - 2, 0)
        if not save:
            fields.clear()

    def validate(self, editor):
        if editor.changed:
            if not editor.assign():
                editor.position = 0
                editor.paint(self.terminal)
                return False
            self.updated = True
        editor.reset()
        editor.paint(self.terminal)
        if editor.field.valid is None:
            return True
        result = self.check_valid(editor.field)
        editor.reset()
        editor.paint(self.terminal)
        return result

    def check_valid(self, field):
        if field.valid is None:
            return True
        result = self.evaluate(field.valid)
        if type(result) is not bool:
            raise ValueError("GET VALID must return a logical value")
        return result
