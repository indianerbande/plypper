"""A database-backed TBrowse over the current work area's record order."""

from bisect import bisect_left
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .runtime import Block


PROPERTIES = {
    "COLSEP": "column_separator",
    "HEADSEP": "heading_separator",
    "COLPOS": "col_pos",
    "ROWPOS": "row_pos",
    "ROWCOUNT": "row_count",
    "HITTOP": "hit_top",
    "HITBOTTOM": "hit_bottom",
}
VERTICAL_MOVES = {"UP", "DOWN", "PAGEUP", "PAGEDOWN", "GOTOP", "GOBOTTOM"}


@dataclass(frozen=True)
class TBColumn:
    heading: str
    block: "Block"


class TBrowse:
    def __init__(self, database, terminal, evaluate, top, left, bottom, right):
        if not (0 <= top <= bottom < terminal.row_count and 0 <= left <= right < terminal.column_count):
            raise ValueError("Invalid TBrowse rectangle")
        self.database = database
        self.terminal = terminal
        self.evaluate = evaluate
        self.top, self.left, self.bottom, self.right = top, left, bottom, right
        self.columns = []
        self.widths = None
        self.column_separator = " "
        self.heading_separator = ""
        self.first_record = bisect_left(self.record_order(), database.position)
        self.col_pos = 1
        self.hit_top = self.hit_bottom = False

    @property
    def has_headings(self):
        return any(column.heading for column in self.columns)

    @property
    def first_row(self):
        heading_rows = 1 + bool(self.heading_separator) if self.has_headings else 0
        return self.top + heading_rows

    @property
    def row_count(self):
        return self.bottom - self.first_row + 1

    @property
    def row_pos(self):
        position = bisect_left(self.record_order(), self.database.position)
        return max(0, position - self.first_record) + 1

    def record_order(self):
        self.database.refresh()
        if self.database.hide_deleted or self.database.filter is not None:
            return list(self.database.visible_positions())
        return range(self.database.record_count())

    def get(self, name):
        if name not in PROPERTIES:
            raise ValueError(f"Unsupported TBrowse property: {name}")
        return getattr(self, PROPERTIES[name])

    def set(self, name, value):
        if name not in ("COLSEP", "HEADSEP") or not isinstance(value, str):
            raise ValueError(f"Unsupported TBrowse property assignment: {name}")
        if name == "HEADSEP" and len(value) > 1:
            raise ValueError("TBrowse HEADSEP requires at most one character")
        setattr(self, PROPERTIES[name], value)

    def send(self, name, args):
        if name == "ADDCOLUMN":
            if len(args) != 1 or not isinstance(args[0], TBColumn):
                raise ValueError("TBrowse ADDCOLUMN requires a TBColumn")
            self.columns.append(args[0])
            self.widths = None
            return self
        if args:
            raise ValueError(f"Unexpected arguments for TBrowse {name}")
        if name == "FORCESTABLE":
            return self.force_stable()
        if name in VERTICAL_MOVES:
            self.move_vertical(name)
        elif name in ("LEFT", "RIGHT"):
            self.hit_top = self.hit_bottom = False
            step = 1 if name == "RIGHT" else -1
            self.col_pos = min(max(self.col_pos + step, 1), max(1, len(self.columns)))
        else:
            raise ValueError(f"Unsupported TBrowse method: {name}")
        return self

    def bounds(self, order):
        if self.row_count < 1:
            raise ValueError("The TBrowse rectangle has no data rows")
        count = len(order)
        last = max(0, count - 1)
        last_window = self.last_window(count)
        position = min(bisect_left(order, self.database.position), last)
        self.first_record = min(self.first_record, position, last_window)
        self.first_record = max(self.first_record, position - self.row_count + 1)
        return position, last, last_window

    def last_window(self, count):
        return max(0, count - self.row_count)

    def move_vertical(self, name):
        order = self.record_order()
        position, last, last_window = self.bounds(order)
        self.hit_top = self.hit_bottom = False
        if name in ("GOTOP", "GOBOTTOM"):
            self.first_record = 0 if name == "GOTOP" else last_window
            target = 0 if name == "GOTOP" else last
        else:
            downward = name in ("DOWN", "PAGEDOWN")
            step = 1 if downward else -1
            if name in ("PAGEUP", "PAGEDOWN"):
                # Keep the data row within the window while the window moves.
                # An already pinned window sends the cursor to its end.
                window = min(max(self.first_record + step * self.row_count, 0), last_window)
                if window == self.first_record:
                    target = last if downward else 0
                else:
                    target = position + window - self.first_record
                    self.first_record = window
            else:
                target = position + step
            target = min(max(target, 0), last)
            self.hit_top = not downward and target == position
            self.hit_bottom = downward and target == position
        self.database.move_to(order[target] if order else self.database.record_count(), bof=not order)

    def value(self, column):
        result = self.evaluate(column.block)
        if not isinstance(result, str):
            raise ValueError("This TBrowse profile requires character column expressions")
        return result

    def force_stable(self):
        if not self.columns:
            raise ValueError("TBrowse requires at least one column")
        order = self.record_order()
        position, _, _ = self.bounds(order)
        record = order[position] if order else self.database.record_count()
        self.database.position = record
        if self.widths is None:
            self.widths = [max(len(column.heading), len(self.value(column))) for column in self.columns]
        gap = len(self.column_separator)
        used = sum(self.widths) + gap * (len(self.widths) - 1)
        width = self.right - self.left + 1
        if used > width or any(value == 0 for value in self.widths):
            raise ValueError("The TBrowse columns must fit inside the rectangle")
        padding = (width - used) // 2
        indent = " " * padding
        if self.has_headings:
            headings = [column.heading.ljust(size) for column, size in zip(self.columns, self.widths)]
            self.terminal.write(self.top, self.left, (indent + (" " * gap).join(headings)).ljust(width))
            if self.heading_separator:
                self.terminal.write(self.top + 1, self.left, self.heading_separator * width)

        selected = None
        try:
            for row in range(self.first_row, self.bottom + 1):
                current = self.first_record + row - self.first_row
                if current < len(order):
                    self.database.position = order[current]
                    fields = [
                        self.value(column)[:size].ljust(size)
                        for column, size in zip(self.columns, self.widths)
                    ]
                    line = indent + self.column_separator.join(fields)
                    if current == position:
                        selected = fields[self.col_pos - 1]
                else:
                    line = ""
                self.terminal.write(row, self.left, line.ljust(width))
        finally:
            self.database.position = record

        row = self.first_row + self.row_pos - 1
        col = self.left + padding + sum(self.widths[:self.col_pos - 1]) + gap * (self.col_pos - 1)
        if selected is not None:
            self.terminal.write(row, col, selected, self.terminal.enhanced)
        self.terminal.cursor(row, col)
        return True
