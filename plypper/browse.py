"""A database-backed TBrowse over the current work area's record order."""

from bisect import bisect_left
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .dates import ClipperDate
from .numeric import NUMERIC_TYPES, number_text
from .terminal import color_attribute

if TYPE_CHECKING:
    from .runtime import Block


PROPERTIES = {
    "NTOP": "top",
    "NLEFT": "left",
    "NBOTTOM": "bottom",
    "NRIGHT": "right",
    "COLSEP": "column_separator",
    "HEADSEP": "heading_separator",
    "COLORSPEC": "color_spec",
    "FREEZE": "freeze",
    "COLPOS": "col_pos",
    "LEFTVISIBLE": "left_visible",
    "RIGHTVISIBLE": "right_visible",
    "ROWPOS": "row_pos",
    "ROWCOUNT": "row_count",
    "HITTOP": "hit_top",
    "HITBOTTOM": "hit_bottom",
}
VERTICAL_MOVES = {"UP", "DOWN", "PAGEUP", "PAGEDOWN", "GOTOP", "GOBOTTOM"}


@dataclass
class TBColumn:
    heading: str
    block: "Block"
    default_colors: tuple[int, int] = (1, 2)

    def get(self, name):
        if name == "HEADING":
            return self.heading
        if name == "BLOCK":
            return self.block
        if name != "DEFCOLOR":
            raise KeyError(name)
        return list(self.default_colors)

    def set(self, name, value):
        if name == "HEADING" and isinstance(value, str):
            self.heading = value
            return
        if name != "DEFCOLOR":
            raise KeyError(name)
        if not isinstance(value, list) or len(value) != 2 or any(type(index) is not int or index < 1 for index in value):
            raise ValueError("TBColumn DEFCOLOR requires two positive color indices")
        self.default_colors = tuple(value)

    def send(self, name, args):
        if args:
            value, = args
            self.set(name, value)
        return self.get(name)


class TBrowse:
    def __init__(self, database, terminal, evaluate, top, left, bottom, right, format_date):
        if not (0 <= top <= bottom < terminal.row_count and 0 <= left <= right < terminal.column_count):
            raise ValueError("Invalid TBrowse rectangle")
        self.database = database
        self.terminal = terminal
        self.evaluate = evaluate
        self.format_date = format_date
        self.top, self.left, self.bottom, self.right = top, left, bottom, right
        self.columns = []
        self.widths = None
        self.numeric_fields = None
        self.color_spec = None
        self.colors = None
        self.freeze = 0
        self.left_visible = 1
        self.right_visible = 0
        self.column_separator = " "
        self.heading_separator = ""
        self.first_record = bisect_left(self.record_order(), database.position)
        self.displayed_row = None
        self.refresh_requested = False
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
        if self.database.table is None:
            return range(0)
        self.database.refresh()
        if self.database.hide_deleted or self.database.filter is not None:
            return list(self.database.visible_positions())
        return range(self.database.record_count())

    def get(self, name):
        if name not in PROPERTIES:
            raise ValueError(f"Unsupported TBrowse property: {name}")
        return getattr(self, PROPERTIES[name])

    def set(self, name, value):
        if name == "COLORSPEC" and isinstance(value, str):
            self.colors = tuple(color_attribute(part) for part in value.split(","))
            self.color_spec = value
        elif name == "FREEZE" and type(value) is int:
            self.freeze = min(max(value, 0), len(self.columns))
            self.left_visible = self.freeze + 1
        elif name in ("COLSEP", "HEADSEP") and isinstance(value, str):
            if name == "HEADSEP" and len(value) > 1:
                raise ValueError("TBrowse HEADSEP requires at most one character")
            setattr(self, PROPERTIES[name], value)
        else:
            raise ValueError(f"Unsupported TBrowse property assignment: {name}")

    def send(self, name, args):
        if name == "ADDCOLUMN":
            if len(args) != 1 or not isinstance(args[0], TBColumn):
                raise ValueError("TBrowse ADDCOLUMN requires a TBColumn")
            self.columns.append(args[0])
            self.widths = None
            return self
        if args:
            raise ValueError(f"Unexpected arguments for TBrowse {name}")
        if name in ("FORCESTABLE", "STABILIZE"):
            return self.force_stable()
        if name in ("REFRESHALL", "REFRESHCURRENT"):
            self.widths = None
            self.refresh_requested = True
        elif name in VERTICAL_MOVES:
            self.move_vertical(name)
        elif name in ("LEFT", "RIGHT"):
            self.hit_top = self.hit_bottom = False
            step = 1 if name == "RIGHT" else -1
            self.col_pos = min(max(self.col_pos + step, 1), max(1, len(self.columns)))
        elif name in ("HOME", "END", "PANHOME", "PANEND", "PANLEFT", "PANRIGHT"):
            target = {
                "HOME": self.left_visible, "END": self.right_visible,
                "PANHOME": 1, "PANEND": len(self.columns),
                "PANLEFT": self.left_visible - 1, "PANRIGHT": self.right_visible + 1,
            }[name]
            self.hit_top = self.hit_bottom = False
            self.col_pos = min(max(target, 1), max(1, len(self.columns)))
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
        if self.displayed_row is None:
            self.first_record = min(self.first_record, last_window)
        self.first_record = min(self.first_record, position)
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
                limit = max(self.first_record, last_window)
                window = min(max(self.first_record + step * self.row_count, 0), limit)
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

    def numeric_field(self, column):
        # DBF access returns plain numbers. Recover the declared display width
        # when the entire column expression is one field from this work area.
        match column.block.code:
            case [["GET_NAME" | "GET_SELECTED_FIELD", name], ["RETURN"]]:
                position = self.database.field_pos(name)
            case _:
                return None
        if position:
            field = self.database.area().field(position)
            if field.kind == "N":
                return field
        return None

    def value(self, index):
        result = self.evaluate(self.columns[index].block)
        if isinstance(result, str):
            return result
        if type(result) in NUMERIC_TYPES:
            field = self.numeric_fields[index]
            return number_text(result, field.length, field.decimals) if field else number_text(result)
        if isinstance(result, ClipperDate):
            return self.format_date(result)
        if type(result) is bool:
            return "T" if result else "F"
        raise ValueError("Unsupported TBrowse column expression")

    def layout(self):
        available = self.right - self.left + 1
        gap = len(self.column_separator)
        frozen = list(range(self.freeze))
        frozen_width = sum(self.widths[index] for index in frozen) + gap * max(0, self.freeze - 1)
        if frozen_width > available:
            raise ValueError("The frozen TBrowse columns do not fit inside the rectangle")
        first = max(self.freeze, min(self.left_visible - 1, self.col_pos - 1))
        while True:
            visible = frozen.copy()
            used = frozen_width
            for index in range(first, len(self.columns)):
                space = self.widths[index] + (gap if visible else 0)
                if used + space > available:
                    break
                visible.append(index)
                used += space
            if self.col_pos - 1 in visible:
                break
            if first >= self.col_pos - 1:
                raise ValueError("The selected TBrowse column does not fit inside the rectangle")
            first += 1

        self.left_visible = first + 1
        self.right_visible = visible[-1] + 1
        start = self.left + (available - used) // 2
        layout = []
        for index in visible:
            layout.append((index, start, self.widths[index]))
            start += self.widths[index] + gap
        return layout

    def force_stable(self):
        if not self.columns:
            raise ValueError("TBrowse requires at least one column")
        order = self.record_order()
        position, last, _ = self.bounds(order)
        if self.refresh_requested and self.displayed_row is not None:
            # Clipper keeps the focused screen row when rebuilding the viewport.
            # PACK may have moved the work area to the first record.
            self.first_record = max(0, position - self.displayed_row)
            refreshed = min(self.first_record + self.displayed_row, last)
            if refreshed != position:
                self.database.move_to(order[refreshed])
                position = refreshed
        self.refresh_requested = False
        record = order[position] if order else self.database.record_count()
        self.database.position = record
        if self.widths is None:
            self.numeric_fields = [self.numeric_field(column) for column in self.columns]
            self.widths = [max(1, len(column.heading), len(self.value(index)))
                           for index, column in enumerate(self.columns)]
        layout = self.layout()
        colors = self.colors or self.terminal.colors
        width = self.right - self.left + 1
        cursor_col = next(start for index, start, _ in layout if index == self.col_pos - 1)

        if self.has_headings:
            self.terminal.write(self.top, self.left, " " * width, colors[0])
            for index, start, size in layout:
                column = self.columns[index]
                normal = self.column_color(colors, column.default_colors[0])
                self.terminal.write(self.top, start, column.heading.ljust(size), normal)
            if self.heading_separator:
                self.terminal.write(self.top + 1, self.left, self.heading_separator * width, colors[0])

        try:
            empty_fields = None
            for row in range(self.first_row, self.bottom + 1):
                current = self.first_record + row - self.first_row
                self.terminal.write(row, self.left, " " * width, colors[0])
                if current < len(order):
                    self.database.position = order[current]
                    fields = [self.value(index) for index, _, _ in layout]
                else:
                    if empty_fields is None:
                        self.database.position = self.database.record_count()
                        empty_fields = [self.value(index) for index, _, _ in layout]
                    # Clipper displays the EOF field values on the first row of an empty view.
                    fields = empty_fields if current == 0 else [" " * len(value) for value in empty_fields]
                for offset, ((index, start, size), value) in enumerate(zip(layout, fields)):
                    if offset:
                        self.terminal.write(row, start - len(self.column_separator),
                                            self.column_separator, colors[0])
                    numeric = self.numeric_fields[index] is not None
                    # Heading-width padding gets the browse color. Only the
                    # actual field bytes use the column color or highlight.
                    cell = value[:size]
                    col = start + max(0, size - len(cell)) if numeric else start
                    focused = current == position and index == self.col_pos - 1
                    color_index = self.columns[index].default_colors[int(focused)]
                    self.terminal.write(row, col, cell, self.column_color(colors, color_index))
                    if focused:
                        cursor_col = col
        finally:
            self.database.position = record

        self.displayed_row = position - self.first_record
        self.terminal.cursor(self.first_row + self.displayed_row, cursor_col)
        return True

    @staticmethod
    def column_color(colors, index):
        return colors[index - 1] if index <= len(colors) else colors[0]
