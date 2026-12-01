"""CA-Clipper DBEdit record navigation and text layout."""

from bisect import bisect_left
from dataclasses import dataclass

from .browse import TBrowse
from .dates import ClipperDate
from .numeric import NUMERIC_TYPES, number_text
from .picture import picture_text


ROW_KEYS = {3: "PAGEDOWN", 5: "UP", 18: "PAGEUP", 24: "DOWN", 30: "GOBOTTOM", 31: "GOTOP"}
COLUMN_KEYS = {1, 2, 4, 6, 19, 23, 26, 29}
DEFAULT_COLUMN_SEPARATOR = " │ "
DEFAULT_HEADING_SEPARATOR = "═╤═"
DE_IDLE, DE_HITTOP, DE_HITBOTTOM, DE_EMPTY, DE_EXCEPT = range(5)
DE_ABORT, DE_REFRESH = 0, 2


@dataclass(frozen=True)
class EditColumn:
    expression: str
    field_number: int | None
    picture: str
    headings: tuple[str, ...]
    footings: tuple[str, ...]
    head_sep: str
    col_sep: str
    foot_sep: str
    width: int


def column_option(value, index, default):
    if isinstance(value, list):
        value = value[index] if index < len(value) else None
    return value if isinstance(value, str) else default


class DBEdit(TBrowse):
    def __init__(self, database, terminal, evaluate, dates, rectangle, expressions,
                 pictures, headers, head_sep, col_sep, foot_sep, footings):
        self.hidden_start = None
        super().__init__(database, terminal, evaluate, *rectangle, dates.render)
        self.dates = dates
        self.first_column = 0
        self.selected_column = 0
        self.anchor_view()

        fields = database.area().fields
        numbers = {field.name: index for index, field in enumerate(fields, 1)}
        for index, expression in enumerate(expressions or list(numbers)):
            field_number = numbers.get(expression.strip().upper())
            picture = column_option(pictures, index, "")
            heading = column_option(headers, index, expression)
            footing = column_option(footings, index, "")
            headings = tuple(heading.rstrip(";").split(";")) if heading else ()
            footer_lines = tuple(footing.rstrip(";").split(";")) if footing else ()
            value = self.field_text(expression, field_number, picture)
            width = max(1, len(value), *(len(text) for text in (*headings, *footer_lines)))
            self.columns.append(EditColumn(
                expression, field_number, picture, headings, footer_lines,
                column_option(head_sep, index, DEFAULT_HEADING_SEPARATOR),
                column_option(col_sep, index, DEFAULT_COLUMN_SEPARATOR),
                column_option(foot_sep, index, ""), width,
            ))

        self.heading_rows = max(len(column.headings) for column in self.columns)
        self.footing_rows = max(len(column.footings) for column in self.columns)
        self.head_rule = any(column.head_sep for column in self.columns)
        self.foot_rule = any(column.foot_sep for column in self.columns)

    @property
    def first_row(self):
        return self.top + self.heading_rows + self.head_rule

    @property
    def row_count(self):
        return self.bottom - self.first_row + 1 - self.footing_rows - self.foot_rule

    def anchor_view(self):
        db = self.database
        self.hidden_start = None
        order = self.record_order()
        if not order:
            db.move_to(db.record_count(), bof=True, eof=not db.lastrec())
            self.first_record = 0
        elif not db.has_record() or db.off_order_record is not None:
            db.move_to(order[-1])
            self.first_record = len(order) - 1
        else:
            self.first_record = bisect_left(order, db.position)
            if self.first_record == len(order) or order[self.first_record] != db.position:
                self.hidden_start = db.position

    def record_order(self):
        order = super().record_order()
        if self.hidden_start is not None:
            order = list(order)
            order.insert(bisect_left(order, self.hidden_start), self.hidden_start)
        return order

    def last_window(self, count):
        # DBEdit starts at the current record even when that leaves a partial final page.
        return max(self.first_record, super().last_window(count))

    def field_text(self, expression, field_number, picture):
        field = self.database.area().field(field_number) if field_number is not None else None
        if field is not None and field.kind == "M":
            return "  <Memo>  "
        value = self.database.field_get(field_number) if field is not None else self.evaluate(expression)
        if field is not None and type(value) in NUMERIC_TYPES:
            text = number_text(value, field.length, field.decimals)
        elif type(value) in NUMERIC_TYPES:
            text = number_text(value)
        elif isinstance(value, ClipperDate):
            text = self.dates.render(value)
        elif isinstance(value, str):
            text = value
        elif type(value) is bool:
            text = "T" if value else "F"
        else:
            text = ""
        return picture_text(value, picture, text, self.dates) if picture else text

    def column_layout(self):
        available = self.right - self.left + 1
        layout = []
        used = 0
        for column in self.columns[self.first_column:]:
            start = used + (len(column.col_sep) if layout else 0)
            width = min(column.width, available)
            if start + width > available:
                break
            layout.append((column, start, width))
            used = start + width
        return layout, (available - used) // 2

    def move_horizontal(self, code):
        layout, _ = self.column_layout()
        last_column = len(self.columns) - 1
        if code == 1:
            self.selected_column = self.first_column
        elif code == 6:
            self.selected_column = self.first_column + len(layout) - 1
        elif code == 29:
            self.selected_column = self.first_column = 0
        elif code == 23:
            self.selected_column = last_column
        elif code in (4, 19):
            self.selected_column = max(0, min(last_column, self.selected_column + (1 if code == 4 else -1)))
        else:
            if code == 2 and self.first_column + len(layout) == len(self.columns):
                return
            self.first_column = max(0, min(last_column, self.first_column + (1 if code == 2 else -1)))
            layout, _ = self.column_layout()
            self.selected_column = max(self.first_column, min(self.selected_column, self.first_column + len(layout) - 1))

        self.first_column = min(self.first_column, self.selected_column)
        while self.selected_column >= self.first_column + len(self.column_layout()[0]):
            self.first_column += 1

    def paint(self, highlight):
        order = self.record_order()
        db, screen = self.database, self.terminal
        position, _, _ = self.bounds(order)
        width = self.right - self.left + 1
        layout, margin = self.column_layout()
        self.paint_labels(layout, margin, width)

        record = db.position
        selected = self.selected_column - self.first_column
        cursor_row = self.first_row + position - self.first_record
        cursor_col = self.left + margin + layout[selected][1]
        cell = ""
        try:
            for row in range(self.first_row, self.first_row + self.row_count):
                index = self.first_record + row - self.first_row
                db.position = order[index] if index < len(order) else db.record_count()
                has_values = index < len(order) or (not order and row == self.first_row)
                text = " " * margin
                for column_index, (column, _, size) in enumerate(layout):
                    value = self.field_text(column.expression, column.field_number, column.picture)[:size] if has_values else ""
                    offset = 0 if column.picture else (size - len(value)) // 2
                    if column_index:
                        text += column.col_sep
                    text += (" " * offset + value).ljust(size)
                    if row == cursor_row and column_index == selected:
                        cursor_col += offset
                        cell = value
                screen.write(row, self.left, text.ljust(width))
        finally:
            db.position = record
        if highlight and order:
            screen.write(cursor_row, cursor_col, cell, screen.enhanced)
        screen.cursor(cursor_row, cursor_col)

    def paint_labels(self, layout, margin, width):
        def label_line(row, *, footer):
            cells = [" "] * width
            for column, start, size in layout:
                lines = column.footings if footer else column.headings
                index = row if footer else row - self.heading_rows + len(lines)
                if 0 <= index < len(lines):
                    start += margin
                    cells[start:start + size] = list(lines[index][:size].ljust(size))
            return "".join(cells)

        def rule_line(*, footer):
            cells = []
            for index, (column, _, size) in enumerate(layout):
                separator = column.foot_sep if footer else column.head_sep
                fill = separator[-1:] or " "
                if index:
                    gap = len(column.col_sep)
                    cells.extend(separator[:-1][:gap].ljust(gap, fill))
                else:
                    cells.extend(fill * margin)
                cells.extend(fill * size)
            return "".join(cells).ljust(width, fill)

        for index in range(self.heading_rows):
            self.terminal.write(self.top + index, self.left, label_line(index, footer=False))
        if self.head_rule:
            self.terminal.write(self.first_row - 1, self.left, rule_line(footer=False))
        if self.foot_rule:
            self.terminal.write(self.bottom - self.footing_rows, self.left, rule_line(footer=True))
        for index in range(self.footing_rows):
            self.terminal.write(self.bottom - self.footing_rows + 1 + index, self.left, label_line(index, footer=True))

    def move_key(self, code):
        if code in ROW_KEYS:
            if self.record_order():
                if code == 30:
                    self.first_record = 0
                self.move_vertical(ROW_KEYS[code])
        elif code in COLUMN_KEYS:
            self.hit_top = self.hit_bottom = False
            self.move_horizontal(code)
        else:
            return False
        return True

    def idle_mode(self):
        if not self.record_order():
            return DE_EMPTY
        if self.hit_top:
            return DE_HITTOP
        if self.hit_bottom:
            return DE_HITBOTTOM
        return DE_IDLE

    def run_callback(self, callback):
        db, screen = self.database, self.terminal
        mode = self.idle_mode()
        while True:
            if mode == DE_EXCEPT or (mode is not None and not screen.injected_keys):
                self.paint(highlight=False)
                selection = db.recno(), db.position, db.has_record()
                response = callback(mode, self.selected_column + 1)
                action = response if type(response) in NUMERIC_TYPES else None
                if action == DE_ABORT:
                    return True

                # Keep the current screen row for edits to the selected record.
                # A callback that moves the database cursor starts the view at the new record.
                if (db.recno(), db.position, db.has_record()) != selection:
                    self.anchor_view()
                self.hit_top = self.hit_bottom = False
                mode = self.idle_mode() if action == DE_REFRESH else None
                if mode is not None:
                    continue

            self.paint(highlight=True)
            event = next(screen.events(), None)
            if event is None:
                self.paint(highlight=False)
                return True
            _, code = event
            mode = self.idle_mode() if self.move_key(code) else DE_EXCEPT

    def run(self, callback=None):
        if self.row_count < 1:
            return False
        screen = self.terminal
        cursor_style = screen.set_cursor_style(0)
        try:
            if callback is not None:
                return self.run_callback(callback)
            self.paint(highlight=True)
            for _, code in screen.events():
                if code in (13, 27):
                    self.paint(highlight=False)
                    return True
                if self.move_key(code):
                    self.paint(highlight=True)
            self.paint(highlight=False)
            return True
        finally:
            screen.set_cursor_style(cursor_style)
            if self.hidden_start is not None and self.database.position == self.hidden_start:
                self.hidden_start = None
                order = self.record_order()
                if order:
                    self.database.move_to(order[max(0, bisect_left(order, self.database.position) - 1)])


def dbedit(database, terminal, evaluate, dates, invoke, top=None, left=None, bottom=None, right=None,
           columns=None, user_function=None, pictures=None, headers=None, heading_separator=None,
           column_separator=None, footing_separator=None, footings=None):
    if columns is not None and (not isinstance(columns, list) or not all(isinstance(item, str) for item in columns)):
        raise ValueError("DBEDIT columns must be a list of expressions")
    defaults = (0, 0, terminal.row_count - 1, terminal.column_count - 1)
    rectangle = tuple(int(value) if value is not None else default
                      for value, default in zip((top, left, bottom, right), defaults))
    name = user_function.strip().upper() if isinstance(user_function, str) else ""
    callback = (lambda mode, column: invoke(name, [mode, column])) if name else None
    return DBEdit(database, terminal, evaluate, dates, rectangle, columns, pictures, headers,
                  heading_separator, column_separator, footing_separator, footings).run(callback)
