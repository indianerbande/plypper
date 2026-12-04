"""Tk window for the fixed plypper text grid."""

from collections import deque
from contextlib import contextmanager
from tkinter import BooleanVar, Canvas, TclError, Tk, font

from .terminal import CONTROL_KEYS, KEY_CODES, VGA_PALETTE, GraphicsPointer, Terminal


KEY_NAMES = {
    "Caps_Lock": "caps-lock", "Num_Lock": "num-lock", "Scroll_Lock": "scroll-lock", "KP_Add": "keypad-plus",
    "KP_Left": "left", "KP_Right": "right", "KP_Up": "up", "KP_Down": "down",
    "KP_Home": "home", "KP_End": "end", "KP_Prior": "pageup", "KP_Next": "pagedown",
    "Return": "enter", "KP_Enter": "enter", "Escape": "esc",
    "BackSpace": "backspace", "Delete": "delete", "Tab": "tab",
    "ISO_Left_Tab": "backtab", "Left": "left", "Right": "right",
    "Up": "up", "Down": "down", "Home": "home", "End": "end",
    "Prior": "pageup", "Next": "pagedown", "Insert": "insert",
    **{f"F{number}": f"f{number}" for number in range(1, 13)},
}
CONTROL_NAVIGATION = {"left", "right", "home", "end", "pageup", "pagedown"}
MARGIN = 10
MIN_FONT = 6
BACKGROUND = VGA_PALETTE[0]


class WindowClosed(Exception):
    """The user closed a window while the program was waiting for a key."""


class WindowTerminal(Terminal):
    def __init__(self, mode):
        super().__init__(mode)
        self.ansi_stream = None
        try:
            self.root = Tk()
        except TclError as error:
            raise ValueError(f"Cannot open the text window: {error}") from error
        self.canvas = Canvas(self.root, background="#171717", borderwidth=0, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        family = font.nametofont("TkFixedFont", root=self.root).actual("family")
        self.font = font.Font(root=self.root, family=family)
        self.queue = deque()
        self.wake = BooleanVar(master=self.root)
        self.closed = self.finished = False
        self.redraw_id = None
        self.blink_id = None
        self.blink_visible = True
        self.viewport = None
        self.pointer_buttons = 0

        self.render_clear()
        cell_width, cell_height = self.font_size(16)
        width = min(cell_width * self.column_count + 2 * MARGIN, self.root.winfo_screenwidth() * 9 // 10)
        height = min(cell_height * self.row_count + 2 * MARGIN, self.root.winfo_screenheight() * 4 // 5)
        self.root.geometry(f"{width}x{height}")
        self.canvas.bind("<Configure>", self.invalidate)
        self.canvas.bind("<Motion>", self.pointer_changed)
        self.canvas.bind("<ButtonPress>", self.pointer_down)
        self.canvas.bind("<ButtonRelease>", self.pointer_up)
        self.root.bind("<KeyPress>", self.key_pressed)
        self.root.protocol("WM_DELETE_WINDOW", self.request_close)
        self.canvas.focus_set()

    def font_size(self, pixels):
        self.font.configure(size=-pixels)
        return self.font.measure("M"), self.font.metrics("linespace")

    def fit_cells(self, width, height):
        rows, columns = self.video.grid
        low, high = MIN_FONT, max(MIN_FONT, height * 2 // rows)
        largest = MIN_FONT
        while low <= high:
            size = (low + high) // 2
            cell_width, cell_height = self.font_size(size)
            if cell_width * columns <= width and cell_height * rows <= height:
                largest = size
                low = size + 1
            else:
                high = size - 1
        return self.font_size(largest)

    def render_clear(self):
        self.root.title(f"plypper · {self.column_count} × {self.row_count}")
        cell_width, cell_height = self.font_size(MIN_FONT)
        self.root.minsize(
            self.column_count * cell_width + 2 * MARGIN,
            self.row_count * cell_height + 2 * MARGIN,
        )
        self.viewport = None
        self.invalidate()

    def render_cursor(self):
        self.invalidate()

    def render_text(self, row, col, text, attribute):
        self.invalidate()

    def pause(self, milliseconds):
        self.root.update()
        if self.closed:
            raise WindowClosed
        super().pause(milliseconds)

    def invalidate(self, event=None):
        if not self.closed and self.redraw_id is None:
            self.redraw_id = self.root.after_idle(self.redraw)

    def redraw(self):
        self.redraw_id = None
        width, height = self.canvas.winfo_width(), self.canvas.winfo_height()
        viewport = (width, height)
        if self.viewport != viewport:
            self.cell_width, self.cell_height = self.fit_cells(width - 2 * MARGIN, height - 2 * MARGIN)
            self.viewport = viewport
        step_x, step_y = self.cell_width, self.cell_height
        rows, columns = self.video.grid
        screen_width, screen_height = step_x * columns, step_y * rows
        x0, y0 = (width - screen_width) // 2, (height - screen_height) // 2
        self.canvas.delete("all")
        self.canvas.create_rectangle(
            x0, y0, x0 + screen_width, y0 + screen_height, fill=BACKGROUND, width=0,
            tags=("screen",),
        )

        has_blink = False
        screen, colors = self.video.visible_cells(self)
        palette = self.video.palette()
        normal, bright = self.video.selected
        bitmap = any(bank != 1 or bank in self.video.changed_fonts for bank in (normal, bright))
        for row, (characters, attributes) in enumerate(zip(screen, colors)):
            y = y0 + row * step_y
            for col, (char, attribute) in enumerate(zip(characters, attributes)):
                x = x0 + col * step_x
                background = palette[(attribute >> 4) & 7]
                foreground = palette[attribute & 15]
                blinking = attribute & 128 and (bitmap or char != " ")
                has_blink = has_blink or blinking
                if background != BACKGROUND:
                    self.canvas.create_rectangle(x, y, x + step_x, y + step_y, fill=background, width=0,
                                                 tags=(f"bg-{row}-{col}",))
                if blinking and not self.blink_visible:
                    continue
                if bitmap:
                    bank = bright if attribute & 8 else normal
                    offset = char.encode("cp437", errors="replace")[0] * self.video.height
                    rows_of_bits = self.video.font(bank)[offset:offset + self.video.height]
                    for line, bits in enumerate(rows_of_bits):
                        for bit in range(8):
                            if bits & (128 >> bit):
                                self.canvas.create_rectangle(
                                    x + bit * step_x / 8, y + line * step_y / self.video.height,
                                    x + (bit + 1) * step_x / 8, y + (line + 1) * step_y / self.video.height,
                                    width=0, fill=foreground, tags=(f"cell-{row}-{col}",))
                elif char != " " and char.isprintable():
                    self.canvas.create_text(
                        x, y, anchor="nw", font=self.font, text=char,
                        fill=foreground,
                        tags=(f"cell-{row}-{col}",),
                    )

        row, col = self.video.displayed_cursor(self)
        if self.cursor_style and not self.finished and 0 <= row < rows and 0 <= col < columns:
            x = x0 + col * step_x
            y = y0 + (row + 1) * step_y
            color = colors[row][col] & 15
            self.canvas.create_rectangle(
                x, y - max(1, step_y // 8), x + step_x, y, fill=palette[color],
                width=0, tags=("cursor",),
            )
        if has_blink and self.blink_id is None:
            self.blink_id = self.root.after(500, self.toggle_blink)
        elif not has_blink and self.blink_id is not None:
            self.root.after_cancel(self.blink_id)
            self.blink_id = None
            self.blink_visible = True

    def toggle_blink(self):
        self.blink_id = None
        self.blink_visible = not self.blink_visible
        self.invalidate()

    def text_pointer_visibility(self, visible):
        self.canvas.configure(cursor="" if visible else "none")

    def poll_text_pointer(self):
        if self.text_pointer_handler is not None and not self.closed:
            self.root.update()

    def pointer_changed(self, event):
        if self.text_pointer_handler is None or self.viewport is None or self.finished:
            return
        rows, columns = self.video.grid
        left = (self.viewport[0] - columns * self.cell_width) // 2
        top = (self.viewport[1] - rows * self.cell_height) // 2
        col = min(max((event.x - left) // self.cell_width, 0), columns - 1)
        row = min(max((event.y - top) // self.cell_height, 0), rows - 1)
        self.text_pointer_handler(GraphicsPointer(col * 8, row * 8, self.pointer_buttons))

    def pointer_down(self, event):
        self.pointer_buttons |= {1: 1, 2: 4, 3: 2}.get(event.num, 0)
        self.pointer_changed(event)

    def pointer_up(self, event):
        self.pointer_buttons &= ~{1: 1, 2: 4, 3: 2}.get(event.num, 0)
        self.pointer_changed(event)

    def key_pressed(self, event):
        if self.finished:
            return
        key = KEY_NAMES.get(event.keysym, event.char)
        if event.keysym == "Tab" and event.state & 1:
            key = "backtab"
        elif event.state & 4:
            if key in CONTROL_NAVIGATION:
                key = f"ctrl-{key}"
            elif len(key) == 1:
                key = CONTROL_KEYS.get(key.encode("utf-8"), key)
        elif event.state & (8 | 0x20000) and f"alt-{event.keysym.lower()}" in KEY_CODES:
            key = f"alt-{event.keysym.lower()}"
        if key:
            self.queue.append(key)
            self.wake.set(True)
        return "break"

    @contextmanager
    def keys(self):
        yield self.window_keys()

    def window_keys(self):
        while not self.closed:
            if self.queue:
                yield self.queue.popleft()
            else:
                self.root.wait_variable(self.wake)
        raise WindowClosed

    def key_available(self):
        self.root.update()
        if self.closed:
            raise WindowClosed
        return bool(self.queue)

    def request_close(self):
        self.closed = True
        self.root.withdraw()
        self.wake.set(True)
        self.root.quit()

    def close(self):
        self.input_mode.close()
        self.finished = True
        self.invalidate()

    def wait(self):
        if not self.closed:
            self.root.mainloop()

    def destroy(self):
        if self.redraw_id is not None:
            self.root.after_cancel(self.redraw_id)
        if self.blink_id is not None:
            self.root.after_cancel(self.blink_id)
        self.root.destroy()
