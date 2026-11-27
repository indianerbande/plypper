"""Stream the Clipper text screen and read keyboard events over JSON lines."""

from base64 import b64encode
from contextlib import contextmanager
from time import monotonic

from .terminal import KEY_CODES, TEXT_MODES, VGA_PALETTE, Terminal


class TextPanelClosed(Exception):
    """The IDE closed the keyboard stream."""


class TextPanelTerminal(Terminal):
    def __init__(self, mode, read_key, show_screen):
        super().__init__(mode)
        self.display = False
        self.read_key = read_key
        self.show_screen = show_screen
        self.next_frame = 0

    def present(self, *, immediate=False, finished=False):
        now = monotonic()
        if not immediate and now < self.next_frame:
            return
        rows, columns = self.physical_mode
        row, column = self.physical_cursor
        cursor = None
        if not finished and self.cursor_style and 0 <= row < rows and 0 <= column < columns:
            cursor = {"row": row, "column": column, "style": self.cursor_style}
        lines, attributes = self.composed_screen()
        frame = {
            "columns": columns,
            "lines": lines,
            "attributes": b64encode(b"".join(attributes)).decode("ascii"),
            "palette": VGA_PALETTE,
            "cursor": cursor,
        }
        self.show_screen(frame)
        self.next_frame = now + 1 / 30

    def render_clear(self):
        self.present()

    def render_cursor(self):
        self.present()

    def render_text(self, row, col, text, attribute):
        self.present()

    def pause(self, milliseconds):
        self.present(immediate=True)
        super().pause(milliseconds)

    def close(self):
        self.input_mode.close()

    @contextmanager
    def keys(self):
        yield self.panel_keys()

    def panel_keys(self):
        while True:
            self.present(immediate=True)
            key = self.read_key()
            if key is None:
                raise TextPanelClosed
            if isinstance(key, dict):
                mode = key.get("textMode")
                if isinstance(mode, str) and mode in TEXT_MODES:
                    self.resize_panel(*TEXT_MODES[mode])
            if isinstance(key, str) and (key in KEY_CODES or len(key) == 1):
                yield key

    def resize_panel(self, rows, columns):
        """Change the host's grid, preserving the intersecting cells and open text windows."""
        if (rows, columns) == self.physical_mode:
            return
        base = self.base
        blank = bytes((self.standard,))
        for row in range(rows):
            if row < len(base.rows):
                base.rows[row] = base.rows[row][:columns].ljust(columns)
                base.attributes[row] = base.attributes[row][:columns].ljust(columns, blank)
            else:
                base.rows.append(" " * columns)
                base.attributes.append(bytearray(blank) * columns)
        del base.rows[rows:]
        del base.attributes[rows:]
        last_row = rows - 1
        last_col = columns - 1
        base.cursor = min(base.cursor[0], last_row), min(base.cursor[1], last_col)
        if base.last_row is not None:
            base.last_row = min(base.last_row, last_row)
        if not self.active_window:
            self.row_count, self.column_count = rows, columns
            self.row, self.col = min(self.row, last_row), min(self.col, last_col)
            if self.last_row is not None:
                self.last_row = min(self.last_row, last_row)
        if self.window_board is not None:
            top, left, bottom, right = self.window_board
            self.window_board = min(top, last_row), min(left, last_col), min(bottom, last_row), min(right, last_col)
