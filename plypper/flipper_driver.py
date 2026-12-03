"""Route Clipper's character-cell operations to the Flipper graphics raster."""

from itertools import groupby


class ScreenDriver:
    def __init__(self, flipper):
        self.flipper = flipper
        self.enabled = False
        self.buffered = False
        self.scrolls = 0
        self.font = 2
        self.cursor_color, self.cursor_height = 15, 2
        self.rows, self.columns = 25, 80
        self.top = self.left = 0
        self.text_mode_size = None

    def setup(self, rows=None, columns=None):
        self.enabled = True
        self.buffered = rows is not None and columns is not None
        self.rows, self.columns = (int(rows), int(columns)) if self.buffered else (25, 80)
        self.top = self.left = self.scrolls = 0
        self.activate()

    def activate(self):
        f = self.flipper
        if not self.enabled or f.terminal.graphics is not f.screen:
            return
        if self.text_mode_size is None:
            self.text_mode_size = f.terminal.physical_mode
        f.screen.driver = self
        self.resize()

    def activate_bios_text(self):
        # Clipper programs also use BIOS text cells for prompts inside graphics
        # modes without linking the Summer '87 screen driver.
        f = self.flipper
        if self.text_mode_size is None:
            self.text_mode_size = f.terminal.physical_mode
        self.font = 1 if f.screen.height <= 200 else 2
        font = self.style().font
        self.top = self.left = 0
        self.rows, self.columns = f.screen.height // font.height, f.screen.width // font.cell_width
        f.screen.driver = self
        self.resize()

    def deactivate(self):
        self.flipper.screen.driver = None
        if self.text_mode_size is not None:
            self.flipper.terminal.resize_panel(*self.text_mode_size)
            self.text_mode_size = None

    def resize(self):
        if self.flipper.screen.driver is self:
            self.flipper.terminal.resize_panel(max(1, min(512, self.rows)), max(1, min(512, self.columns)))

    def size(self, *args):
        if len(args) == 2:
            args = (0, 0, *args)
        top, left, bottom, right = map(int, args)
        if 0 <= top <= bottom and 0 <= left <= right:
            self.top, self.left = top, left
            self.rows, self.columns = bottom - top + 1, right - left + 1
            self.resize()

    def select_font(self, handle=None):
        if handle in self.flipper.fonts.styles:
            self.font = int(handle)
        return self.font

    def cursor(self, color, height):
        self.cursor_color = self.flipper.color(color)
        self.cursor_height = max(0, int(height))
        self.flipper.terminal.render_graphics()

    def style(self):
        return self.flipper.fonts.styles.get(self.font) or self.flipper.fonts.styles[2]

    def paint(self, row, col, text, attribute):
        fonts = self.flipper.fonts
        style = self.style()
        position = fonts.position
        fonts._paint((col + self.left) * style.font.cell_width, (row + self.top) * style.font.height,
                     text, style, (attribute & 15, (attribute >> 4) & 7), fixed=True, render=False)
        fonts.position = position

    def redraw(self):
        rows, attributes = self.flipper.terminal.composed_screen()
        for row, (line, colors) in enumerate(zip(rows, attributes)):
            column = 0
            for attr, group in groupby(colors):
                count = sum(1 for _ in group)
                self.paint(row, column, line[column:column + count], attr)
                column += count

    def cursor_image(self, pixels):
        f = self.flipper
        terminal = f.terminal
        if not terminal.cursor_style or not self.cursor_height:
            return pixels
        row, col = terminal.physical_cursor
        font = self.style().font
        x = f.view.x + (self.left + col) * font.cell_width
        bottom = f.view.y + (self.top + row + 1) * font.height
        width = min(font.cell_width, f.screen.width - x)
        if x < 0 or width <= 0:
            return pixels
        image = pixels.copy()
        for y in range(max(0, bottom - min(font.height, self.cursor_height)), min(bottom, f.screen.height)):
            offset = y * f.screen.width + x
            image[offset:offset + width] = bytes([self.cursor_color]) * width
        return image

    def write(self, snapshot):
        term = self.flipper.terminal
        if term.graphics is not self.flipper.screen or not isinstance(snapshot, str):
            return
        source_cols = self.text_mode_size[1] if self.text_mode_size else term.column_count
        for offset in range(0, len(snapshot) - 1, source_cols * 2):
            row = offset // (source_cols * 2)
            if row >= term.row_count:
                break
            data = snapshot[offset:offset + min(source_cols, term.column_count) * 2]
            term.paint_cells(zip(data[::2], data[1::2].encode("cp437")), row, 0)

    def read_scrolls(self):
        count, self.scrolls = self.scrolls, 0
        return count
