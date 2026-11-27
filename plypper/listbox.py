"""List boxes hosted by the Clipper text-mode GET system."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .choice import letter_selection
from .numeric import NUMERIC_TYPES
from .terminal import DEFAULT_COLORS, KEY_CODES, color_attribute

if TYPE_CHECKING:
    from .runtime import Accessor, Block, Cell


@dataclass
class ListBox:
    row: int
    col: int
    bottom: int
    right: int
    cell: "Cell | Accessor"
    items: list
    valid: "Block | None"
    when: "Block | None"
    name: str
    caption: str | None
    colors: tuple[int, ...]
    first: int = 0

    def __post_init__(self):
        self.height = self.bottom - self.row - 1
        self.width = self.right - self.col - 1
        if self.height < 1 or self.width < 1:
            raise ValueError("LISTBOX requires an interior inside its border")
        self.labels = []
        self.values = []
        for item in self.items:
            if isinstance(item, str):
                label, value = item, item
            elif isinstance(item, list) and len(item) >= 2 and isinstance(item[0], str):
                label, value = item[:2]
            else:
                raise ValueError("LISTBOX items require text or a text/value pair")
            self.labels.append(label)
            self.values.append(value)
        self.searchable = [index for index, label in enumerate(self.labels) if label]

    def selection(self, value):
        if type(value) in NUMERIC_TYPES:
            index = int(value) - 1
            return index if 0 <= index < len(self.labels) else -1
        if isinstance(value, str):
            return next((index for index, item in enumerate(self.values) if item == value), -1)
        raise ValueError("LISTBOX needs a numeric or character GET variable")

    def scroll_to(self, position):
        if position >= 0:
            self.first = min(self.first, position)
            self.first = max(self.first, position - self.height + 1)

    def paint(self, screen, position, *, focused=False):
        normal, selected, active, highlight, border, caption, accelerator = self.colors
        tl, horizontal, tr, vertical, bl, br = "╔═╗║╚╝" if focused else "┌─┐│└┘"
        self.write(screen, self.row, self.col, tl + horizontal * self.width + tr, border)
        for line in range(self.height):
            index = self.first + line
            row = self.row + line + 1
            self.write(screen, row, self.col, vertical + " " * self.width + vertical, border)
            if index < len(self.labels):
                if focused:
                    color = highlight if index == position else active
                else:
                    color = selected if index == position else normal
                self.write(screen, row, self.col + 1, self.labels[index][:self.width].ljust(self.width), color)
        self.write(screen, self.bottom, self.col, bl + horizontal * self.width + br, border)
        if self.caption:
            before, marker, after = self.caption.partition("&")
            text = before + after
            column = self.col - len(text) - 1
            self.write(screen, self.row, column, text, caption)
            if marker and after:
                self.write(screen, self.row, column + len(before), after[0], accelerator)
        screen.cursor(self.row, self.col)

    @staticmethod
    def write(screen, row, col, text, color):
        if col < 0:
            text, col = text[-col:], 0
        if text and 0 <= row < screen.row_count and col < screen.column_count:
            screen.write(row, col, text, color)


def listbox_colors(screen, specification):
    standard, enhanced, border, background, unselected = screen.colors
    if specification is None:
        if tuple(screen.colors) == DEFAULT_COLORS:
            bright = standard | 0x08
            return (standard, bright, bright, enhanced, standard, standard, bright)
        return (unselected, unselected, unselected, enhanced, border, standard, background)
    if isinstance(specification, str):
        colors = specification.split(",")
        if len(colors) == 7:
            return tuple(map(color_attribute, colors))
    raise ValueError("LISTBOX COLOR requires seven color attributes")


class ListBoxEditor:
    def __init__(self, field, screen):
        self.field = field
        self.original = field.cell.value
        self.position = field.selection(self.original)
        self.cursor_style = screen.set_cursor_style(0)
        field.scroll_to(self.position)

    def paint(self, screen):
        self.field.paint(screen, self.position, focused=True)

    def close(self, screen):
        self.field.paint(screen, self.position)
        screen.set_cursor_style(self.cursor_style)

    def edit(self, code):
        if code == KEY_CODES["down"]:
            self.position = min(len(self.field.labels) - 1, self.position + 1)
        elif code == KEY_CODES["up"] and self.position > 0:
            self.position -= 1
        else:
            self.position = letter_selection(self.field.labels, self.field.searchable, self.position, code)
        self.field.scroll_to(self.position)

    def assign(self):
        value = self.original
        numeric = type(value) in NUMERIC_TYPES
        no_selection = self.field.selection(value) < 0
        if self.position >= 0:
            if not numeric:
                value = self.field.values[self.position]
            elif not no_selection:
                value = self.position + 1
        # Clipper retains an out-of-range numeric binding but marks the READ as updated.
        self.field.cell.value = value
        return no_selection or value != self.original
