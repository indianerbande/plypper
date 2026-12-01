"""The Flipper graphics and input calls used by Macapi."""

from dataclasses import dataclass, field

from .terminal import GraphicsPointer, VGA_PALETTE


WIDTH, HEIGHT = 640, 480
BIOS_MODE = 0x12
ASCII_KEYS = {"esc": 27, "enter": 13, "tab": 9, "backspace": 8}


@dataclass
class GraphicsScreen:
    width = WIDTH
    height = HEIGHT
    palette: list[str] = field(default_factory=lambda: list(VGA_PALETTE))
    pixels: bytearray = field(default_factory=lambda: bytearray(WIDTH * HEIGHT))
    mouse_enabled: bool = False
    show_text: bool = False
    cursor_visible: bool = False
    pointer: GraphicsPointer = field(default_factory=lambda: GraphicsPointer(WIDTH // 2, HEIGHT // 2, 0))
    cursor_mask: tuple[int, int, tuple[int, ...], tuple[int, ...]] | None = None

    def image(self, *, show_cursor=True):
        if not show_cursor or not self.cursor_visible or self.cursor_mask is None:
            return self.pixels
        hot_x, hot_y, screen_mask, cursor_mask = self.cursor_mask
        image = self.pixels.copy()
        x0, y0 = self.pointer.x - hot_x, self.pointer.y - hot_y
        for row, (keep, invert) in enumerate(zip(screen_mask, cursor_mask)):
            y = y0 + row
            if 0 <= y < self.height:
                for col in range(16):
                    x = x0 + col
                    if 0 <= x < self.width:
                        mask = 0x8000 >> col
                        offset = y * self.width + x
                        image[offset] = (image[offset] if keep & mask else 0) ^ (15 if invert & mask else 0)
        return image


class Flipper:
    def __init__(self, terminal):
        self.terminal = terminal
        self.screen = GraphicsScreen()
        self.initialized = False
        self.last_ascii = 0
        self.patterns = {}
        self.fill_pattern = 0

    def initialize(self, numeric_buffer=None, character_buffer=None):
        if self.initialized:
            return -2
        self.initialized = True
        return 4

    def graph_mode(self, mode):
        if mode != 4:
            raise ValueError("Flipper supports GRAPHMODE(4) in this profile")
        return BIOS_MODE

    def fullscreen(self):
        if self.terminal.graphics is self.screen:
            return
        if not self.initialized:
            raise ValueError("FSCREEN requires FLIP_INIT")
        self.screen.pixels[:] = bytes(len(self.screen.pixels))
        self.screen.palette[:] = VGA_PALETTE
        self.terminal.set_graphics(self.screen)

    def text_mode(self):
        self.terminal.set_graphics(None)

    def bios_mode(self):
        return BIOS_MODE if self.terminal.graphics is not None else 3

    def set_palette(self, index, red, green, blue):
        index = int(index)
        components = [int(value) for value in (red, green, blue)]
        if not 0 <= index < 16 or any(not 0 <= channel <= 63 for channel in components):
            raise ValueError("SET_VGAPAL requires a palette index 0–15 and RGB components 0–63")
        self.screen.palette[index] = "#" + "".join(f"{(channel * 255 + 31) // 63:02x}" for channel in components)
        self.terminal.render_graphics()

    def pixel(self, x, y, color):
        x, y = int(x), int(y)
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            self.screen.pixels[y * WIDTH + x] = int(color) & 15
            self.terminal.render_graphics()

    def point(self, x, y):
        x, y = int(x), int(y)
        if self.terminal.graphics is not None and 0 <= x < WIDTH and 0 <= y < HEIGHT:
            return self.screen.pixels[y * WIDTH + x]
        return -1

    def edit_pattern(self, index, rows, foreground=None, background=None):
        index = int(index)
        if not 2 <= index <= 10 or len(rows) != 8:
            raise ValueError("PAT_EDFILL requires pattern 2–10 and eight bytes")
        self.patterns[index] = tuple(int(row) & 255 for row in rows), foreground, background

    def select_pattern(self, index):
        index = int(index)
        if index not in (0, 1) and index not in self.patterns:
            raise ValueError("PAT_SETFIL requires a defined pattern")
        self.fill_pattern = index

    def box(self, x1, y1, x2, y2, color):
        left, right = sorted((int(x1), int(x2)))
        top, bottom = sorted((int(y1), int(y2)))
        color = int(color) & 15
        rows, foreground, background = self.patterns.get(self.fill_pattern, ((255,) * 8, color, None))
        foreground = color if foreground is None else int(foreground) & 15
        background = None if background is None else int(background) & 15
        for y in range(max(0, top), min(HEIGHT - 1, bottom) + 1):
            for x in range(max(0, left), min(WIDTH - 1, right) + 1):
                if x in (left, right) or y in (top, bottom):
                    value = color
                elif self.fill_pattern:
                    value = foreground if rows[y % 8] & (0x80 >> (x % 8)) else background
                else:
                    continue
                if value is not None:
                    self.screen.pixels[y * WIDTH + x] = value
        self.terminal.render_graphics()

    def mouse_reset(self):
        self.screen.mouse_enabled = True
        self.screen.cursor_visible = False
        self.screen.pointer = GraphicsPointer(WIDTH // 2, HEIGHT // 2, 0)
        return 3

    def mouse_halt(self):
        self.screen.mouse_enabled = self.screen.cursor_visible = False

    def mouse_regions(self, count):
        if count != 1:
            raise ValueError("REGN_INIT supports one mouse region in this profile")

    def cursor_define(self, x, y, screen, cursor):
        if len(screen) != 16 or len(cursor) != 16:
            raise ValueError("CUR_DEFINE requires two 16-row masks")
        self.screen.cursor_mask = int(x), int(y), tuple(map(int, screen)), tuple(map(int, cursor))

    def mouse_cursor(self, cursor):
        if cursor != 9:
            raise ValueError("MS_CURSOR supports the custom cursor (9) in this profile")

    def cursor_on(self):
        self.screen.cursor_visible = self.screen.mouse_enabled
        self.terminal.render_graphics()

    def key_press(self):
        for key, code in self.terminal.events():
            if isinstance(key, GraphicsPointer):
                self.screen.pointer = key
                self.last_ascii = 0
                return 4
            control_letter = key.startswith("ctrl-") and len(key) == 6
            self.last_ascii = ASCII_KEYS.get(key, code if len(key) == 1 or control_letter else 0)
            return 2
        raise ValueError("Input ended while Flipper was waiting for an event")


FLIPPER_FUNCTIONS = {
    "FLIP_INIT": Flipper.initialize, "GRAPHMODE": Flipper.graph_mode,
    "FSCREEN": Flipper.fullscreen, "TEXTMODE": Flipper.text_mode, "RET_BIOS": Flipper.bios_mode,
    "SET_VGAPAL": Flipper.set_palette, "FPSET": Flipper.pixel, "FPOINT": Flipper.point,
    "PAT_EDFILL": Flipper.edit_pattern, "PAT_SETFIL": Flipper.select_pattern, "FBOX": Flipper.box,
    "MS_RESET": Flipper.mouse_reset, "MS_HALT": Flipper.mouse_halt, "REGN_INIT": Flipper.mouse_regions,
    "CUR_DEFINE": Flipper.cursor_define, "MS_CURSOR": Flipper.mouse_cursor, "MS_CURON": Flipper.cursor_on,
    "KEY_PRESS": Flipper.key_press, "KP_ASCII": lambda flipper: flipper.last_ascii,
}
