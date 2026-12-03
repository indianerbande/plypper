"""Stream the Clipper text screen and read keyboard events over JSON lines."""

from base64 import b64encode
from contextlib import contextmanager
from time import monotonic, sleep

from .terminal import GraphicsPointer, KEY_CODES, TEXT_MODES, VGA_PALETTE, Terminal


class TextPanelClosed(Exception):
    """The IDE closed the keyboard stream."""

NO_KEY = object()


class TextPanelTerminal(Terminal):
    def __init__(self, mode, read_key, show_screen, poll_key=None):
        super().__init__(mode)
        self.display = False
        self.read_key = read_key
        self.poll_key = poll_key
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
        if self.graphics is not None:
            surface = self.graphics
            frame["graphics"] = {
                "width": surface.width,
                "height": surface.height,
                "pixels": b64encode(surface.image(show_cursor=not finished)).decode("ascii"),
                "palette": surface.palette.copy(),
                "mouse": surface.mouse_enabled and not finished,
                "cursorVisible": surface.cursor_visible and surface.cursor_mask is not None and not finished,
            }
            if surface.show_text:
                frame["graphics"]["showText"] = True
        self.show_screen(frame)
        self.next_frame = now + 1 / 30

    def write(self, row, col, text, attribute=None):
        screen = self.graphics
        if screen is not None and screen.driver is None and screen.text_fallback is not None:
            screen.text_fallback()
        super().write(row, col, text, attribute)

    def render_clear(self):
        if self.graphics is not None and self.graphics.driver is not None:
            self.graphics.driver.redraw()
        self.present()

    def render_screen(self):
        if self.graphics is not None and self.graphics.driver is not None:
            self.graphics.driver.redraw()
        self.present()

    def render_cursor(self):
        self.present()

    def render_text(self, row, col, text, attribute):
        if self.graphics is not None and self.graphics.driver is not None:
            self.graphics.driver.paint(row, col, text, attribute)
        self.present()

    def set_graphics(self, screen):
        self.graphics = screen
        self.present(immediate=True)

    def render_graphics(self):
        if self.graphics is not None:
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
            raw = self.read_key() if self.clock is None or self.poll_key is None else self.poll_key()
            if raw is NO_KEY:
                sleep(0.05)
            elif (key := self.panel_key(raw)) is not None:
                yield key

    def panel_key(self, raw):
        if raw is None:
            raise TextPanelClosed
        if isinstance(raw, dict):
            mode = raw.get("textMode")
            if isinstance(mode, str) and mode in TEXT_MODES:
                self.resize_panel(*TEXT_MODES[mode])
            if self.graphics is not None and self.graphics.mouse_enabled and self.graphics.tablet is not None and "tablet" in raw:
                return self.graphics.tablet(raw["tablet"])
            return self.graphics_pointer(raw.get("pointer"))
        if isinstance(raw, str) and (raw in KEY_CODES or len(raw) == 1):
            return raw
        return None

    def poll_event(self):
        if self.injected_keys:
            return super().poll_event()
        self.present()
        if self.poll_key is not None:
            while (raw := self.poll_key()) is not NO_KEY:
                key = self.panel_key(raw)
                if key is not None:
                    return next(self.read_events(iter((key,))), None)
        return None

    def graphics_pointer(self, pointer):
        screen = self.graphics
        if screen is None or not screen.mouse_enabled or not isinstance(pointer, dict):
            return None
        x, y, buttons = (pointer.get(name) for name in ("x", "y", "buttons"))
        if (all(type(value) is int for value in (x, y, buttons))
                and 0 <= x < screen.width and 0 <= y < screen.height and 0 <= buttons <= 7):
            return GraphicsPointer(x, y, buttons)
        return None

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
