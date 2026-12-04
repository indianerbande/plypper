"""A database-backed TBrowse over the current work area's record order."""

from bisect import bisect_left
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from .dates import ClipperDate
from .numeric import NUMERIC_TYPES, number_text
from .terminal import color_attribute

if TYPE_CHECKING:
    from .runtime import Block


PROPERTIES = {
    "CARGO": "cargo",
    "NTOP": "top",
    "NLEFT": "left",
    "NBOTTOM": "bottom",
    "NRIGHT": "right",
    "COLSEP": "column_separator",
    "HEADSEP": "heading_separator",
    "FOOTSEP": "footing_separator",
    "COLORSPEC": "color_spec",
    "FREEZE": "freeze",
    "COLPOS": "col_pos",
    "LEFTVISIBLE": "left_visible",
    "RIGHTVISIBLE": "right_visible",
    "ROWPOS": "row_pos",
    "ROWCOUNT": "row_count",
    "COLCOUNT": "column_count",
    "STABLE": "stable",
    "HITTOP": "hit_top",
    "HITBOTTOM": "hit_bottom",
}
VERTICAL_MOVES = {"UP", "DOWN", "PAGEUP", "PAGEDOWN", "GOTOP", "GOBOTTOM"}


@dataclass
class TBColumn:
    heading: str
    block: "Block"
    default_colors: tuple[int, int] = (1, 2)
    width: int | None = None
    footing: str = ""
    owner: object = field(default=None, repr=False, compare=False)

    def get(self, name):
        if name == "HEADING":
            return self.heading
        if name == "BLOCK":
            return self.block
        if name == "WIDTH":
            return self.width
        if name == "FOOTING":
            return self.footing
        if name != "DEFCOLOR":
            raise KeyError(name)
        return list(self.default_colors)

    def set(self, name, value):
        if name == "HEADING" and isinstance(value, str):
            self.heading = value
            return
        if name == "FOOTING" and isinstance(value, str):
            self.footing = value
            return
        if name == "WIDTH" and type(value) is int and value > 0:
            self.width = value
            return
        if name == "BLOCK" and hasattr(value, "code"):
            self.block = value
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
        self.footing_separator = ""
        self.first_record = bisect_left(self.record_order(), database.position)
        self.displayed_row = None
        self.refresh_requested = False
        self.cargo = None
        self.col_pos = 1
        self.hit_top = self.hit_bottom = False
        self.stable = False

    @property
    def has_headings(self):
        return any(column.heading for column in self.columns)

    @property
    def first_row(self):
        heading_rows = 1 + bool(self.heading_separator) if self.has_headings else 0
        return self.top + heading_rows

    @property
    def row_count(self):
        return self.last_row - self.first_row + 1

    @property
    def last_row(self):
        return self.bottom - any(column.footing for column in self.columns) - bool(self.footing_separator)

    @property
    def column_count(self):
        return len(self.columns)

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
            raise KeyError(name)
        return getattr(self, PROPERTIES[name])

    def set(self, name, value):
        if name == "CARGO":
            self.cargo = value
        elif name == "COLORSPEC" and isinstance(value, str):
            self.colors = tuple(color_attribute(part) for part in value.split(","))
            self.color_spec = value
        elif name == "FREEZE" and type(value) is int:
            self.freeze = min(max(value, 0), len(self.columns))
            self.left_visible = self.freeze + 1
        elif name in ("HITTOP", "HITBOTTOM") and isinstance(value, bool):
            setattr(self, PROPERTIES[name], value)
        elif name in ("COLSEP", "HEADSEP", "FOOTSEP") and isinstance(value, str):
            setattr(self, PROPERTIES[name], value)
        else:
            raise ValueError(f"Unsupported TBrowse property assignment: {name}")

    def send(self, name, args):
        if name == "ADDCOLUMN":
            if len(args) != 1 or not isinstance(args[0], TBColumn):
                raise ValueError("TBrowse ADDCOLUMN requires a TBColumn")
            self.columns.append(args[0])
            self.widths = None
            self.stable = False
            return self
        if name == "GETCOLUMN" and len(args) == 1:
            index = args[0]
            return self.columns[index - 1] if type(index) is int and 1 <= index <= len(self.columns) else None
        if name in PROPERTIES and not args:
            return self.get(name)
        if args:
            raise ValueError(f"Unexpected arguments for TBrowse {name}")
        if name in ("FORCESTABLE", "STABILIZE"):
            return self.force_stable()
        self.stable = False
        if name in ("REFRESHALL", "REFRESHCURRENT", "INVALIDATE"):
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
        if self.database.table is None:
            return None
        match column.block.code:
            case [["GET_NAME" | "GET_SELECTED_FIELD", name], ["RETURN"]]:
                position = self.database.field_pos(name)
            case [["GET_FIELD", None, name], ["RETURN"]]:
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
        margin = (available - used) // 2
        start = self.left if frozen else self.left + margin
        layout = []
        for index in visible:
            if frozen and index == first:
                start += margin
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
        layout = self.prepare_layout()
        focus_row = position - self.first_record

        def fields():
            empty_fields = None
            for offset in range(self.row_count):
                current = self.first_record + offset
                if current < len(order):
                    self.database.position = order[current]
                    yield [self.value(index) for index, _, _ in layout]
                else:
                    if empty_fields is None:
                        self.database.position = self.database.record_count()
                        empty_fields = [self.value(index) for index, _, _ in layout]
                    yield empty_fields if current == 0 else [" " * len(value) for value in empty_fields]

        try:
            self.paint(layout, fields(), focus_row)
        finally:
            self.database.position = record
        return True

    def prepare_layout(self):
        if self.widths is None:
            self.numeric_fields = [self.numeric_field(column) for column in self.columns]
            self.widths = [column.width or max(1, len(column.heading), len(column.footing), len(self.value(index)))
                           for index, column in enumerate(self.columns)]
        return self.layout()

    def paint(self, layout, rows, focus_row):
        colors = self.colors or self.terminal.colors
        width = self.right - self.left + 1
        cursor_col = next(start for index, start, _ in layout if index == self.col_pos - 1)

        gaps = []
        for previous, following in zip(layout, layout[1:]):
            index, start, size = previous
            gaps.append(start + size if index + 1 == self.freeze else following[1] - len(self.column_separator))

        def separator(row, pattern):
            self.terminal.write(row, self.left, pattern[-1] * width, colors[0])
            for gap in gaps:
                self.terminal.write(row, gap, pattern, colors[0])

        if self.has_headings:
            self.terminal.write(self.top, self.left, " " * width, colors[0])
            for index, start, size in layout:
                column = self.columns[index]
                normal = self.column_color(colors, column.default_colors[0])
                self.terminal.write(self.top, start, column.heading.ljust(size), normal)
            if self.heading_separator:
                separator(self.top + 1, self.heading_separator)

        rows = iter(rows)
        for offset in range(self.row_count):
            row = self.first_row + offset
            self.terminal.write(row, self.left, " " * width, colors[0])
            fields = next(rows, None)
            if fields is None:
                fields = [" " * size for _, _, size in layout]
            for column, ((index, start, size), value) in enumerate(zip(layout, fields)):
                if column:
                    self.terminal.write(row, gaps[column - 1], self.column_separator, colors[0])
                cell = value[:size]
                col = start + max(0, size - len(cell)) if self.numeric_fields[index] is not None else start
                focused = offset == focus_row and index == self.col_pos - 1
                color_index = self.columns[index].default_colors[int(focused)]
                self.terminal.write(row, col, cell, self.column_color(colors, color_index))
                if focused:
                    cursor_col = col
        if self.footing_separator:
            separator(self.last_row + 1, self.footing_separator)
        if any(column.footing for column in self.columns):
            self.terminal.write(self.bottom, self.left, " " * width, colors[0])
            for index, start, size in layout:
                self.terminal.write(self.bottom, start, self.columns[index].footing[:size], colors[0])
        self.displayed_row = focus_row
        self.terminal.cursor(self.first_row + self.displayed_row, cursor_col)
        self.stable = True

    @staticmethod
    def column_color(colors, index):
        return colors[index - 1] if index <= len(colors) else colors[0]


class CallbackBrowse(TBrowse):
    callbacks = {"SKIPBLOCK": "skip_block", "GOTOPBLOCK": "go_top_block", "GOBOTTOMBLOCK": "go_bottom_block"}

    def __init__(self, *args, database_navigation=False):
        super().__init__(*args)
        self.database_navigation = database_navigation
        self.skip_block = self.go_top_block = self.go_bottom_block = None

    @property
    def row_pos(self):
        if self.database_navigation and self.skip_block is None:
            return super().row_pos
        return (self.displayed_row or 0) + 1

    def get(self, name):
        if name in self.callbacks:
            return getattr(self, self.callbacks[name])
        return super().get(name)

    def set(self, name, value):
        if name in self.callbacks:
            if value is not None and not hasattr(value, "code"):
                raise ValueError(f"TBrowse {name} requires a code block")
            setattr(self, self.callbacks[name], value)
            self.stable = False
        else:
            super().set(name, value)

    def send(self, name, args):
        if name in self.callbacks:
            if args:
                self.set(name, args[0])
            return self.get(name)
        result = super().send(name, args)
        return self if name == "FORCESTABLE" and not self.database_navigation else result

    def skip(self, count):
        if not count or self.skip_block is None:
            return 0
        moved = self.evaluate(self.skip_block, count)
        if (type(moved) not in NUMERIC_TYPES or int(moved) != moved
                or not min(0, count) <= moved <= max(0, count)):
            raise ValueError("TBrowse SkipBlock must return the actual signed row movement")
        return int(moved)

    def move_vertical(self, name):
        if self.database_navigation and self.skip_block is None:
            return super().move_vertical(name)
        self.hit_top = self.hit_bottom = False
        if name in ("GOTOP", "GOBOTTOM"):
            top = name == "GOTOP"
            action = self.go_top_block if top else self.go_bottom_block
            if action is not None:
                self.evaluate(action)
            self.displayed_row = 0 if top else max(0, self.row_count - 1)
            return
        direction = 1 if name in ("DOWN", "PAGEDOWN") else -1
        count = direction * (self.row_count if name in ("PAGEUP", "PAGEDOWN") else 1)
        moved = self.skip(count)
        self.displayed_row = min(max(self.row_pos - 1 + moved, 0), self.row_count - 1)
        self.hit_top = direction < 0 and moved != count
        self.hit_bottom = direction > 0 and moved != count

    def force_stable(self):
        if self.database_navigation and self.skip_block is None:
            return super().force_stable()
        if not self.columns or self.row_count < 1:
            raise ValueError("TBrowse requires a column and at least one data row")
        layout = self.prepare_layout()
        position = self.skip(-(self.row_pos - 1))
        focus_row = -position
        rows = []
        try:
            for row in range(self.row_count):
                rows.append([self.value(index) for index, _, _ in layout])
                if row + 1 == self.row_count or self.skip(1) != 1:
                    break
                position += 1
        finally:
            if self.skip(-position) != -position:
                raise ValueError("TBrowse SkipBlock could not restore the current row")
        self.paint(layout, rows, focus_row)
        return True
