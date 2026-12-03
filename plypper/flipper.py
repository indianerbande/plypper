"""The Flipper graphics and input profile for Plypper's text panel."""

from dataclasses import dataclass, field
from decimal import Decimal
from math import atan2, ceil, cos, degrees, floor, radians, sin
from operator import and_, or_, xor
from pathlib import Path
import re
from time import sleep

from .flipper_cad import CAD_FUNCTIONS, Cad
from .flipper_driver import ScreenDriver
from .flipper_position import Position
from .flipper_viewfile import DiskImage, ViewFile
from .flipper_image import Raster, pcx_header, pcx_image
from .flipper_font import GraphicText
from .flipper_input import CURSOR_PATTERNS, InputState, bios_time
from .flipper_menu import Menus
from .flipper_output import OUTPUT_FUNCTIONS, PrintOutput
from .flipper_picture import PictureFiles
from .flipper_plot import CHART_FUNCTIONS, Plot
from .printer import Printer
from .storage import FilePaths, data_path
from .terminal import ALT_LETTER_SCANS, GraphicsPointer, VGA_PALETTE


WIDTH, HEIGHT = 640, 480
BIOS_MODE = 0x12
GRAPH_MODES = {
    1: (0x0D, 320, 200, 15),
    2: (0x0E, 640, 200, 15),
    3: (0x10, 640, 350, 15),
    4: (BIOS_MODE, WIDTH, HEIGHT, 15),
    9: (0x0F, 640, 350, 1),
}
ASCII_KEYS = {"esc": 27, "enter": 13, "tab": 9, "backspace": 8}
SCAN_CODES = {
    **ALT_LETTER_SCANS,
    **{character: code for code, character in enumerate("1234567890-=", 0x02)},
    **dict(zip(
        "[];'\x60\\,./ ", (0x1A, 0x1B, 0x27, 0x28, 0x29, 0x2B, 0x33, 0x34, 0x35, 0x39))),
    "esc": 1, "backspace": 0x0E, "tab": 0x0F, "backtab": 0x0F, "enter": 0x1C,
    "home": 0x47, "up": 0x48, "pageup": 0x49, "left": 0x4B, "right": 0x4D,
    "end": 0x4F, "down": 0x50, "pagedown": 0x51, "insert": 0x52, "delete": 0x53,
    **{f"f{number}": 0x3A + number for number in range(1, 11)},
    "f11": 0x85, "f12": 0x86,
}
UNSHIFTED = str.maketrans("!@#$%^&*()_+{}:\"~|<>?", "1234567890-=[];'\x60\\,./")
LINE_PATTERNS = (0xFFFF, 0x8888, 0xF0F0, 0xFCFC, 0xAAAA, 0xFAFA,
                 0xFFCC, 0xFCCC, 0xCCCC, 0xEEEE, 0x8000)
FILL_PATTERNS = (
    (0,) * 8, (255,) * 8, (1, 2, 4, 8, 16, 32, 64, 128),
    (128, 64, 32, 16, 8, 4, 2, 1), (128, 65, 34, 20, 8, 20, 34, 65),
    (17, 34, 68, 136) * 2, (136, 68, 34, 17) * 2, (136, 85, 34, 85) * 2,
    (255, 0, 0, 0) * 2, (136,) * 8, (255, 136, 136, 136) * 2,
)
PICTURE_OPERATIONS = {"P": 1, "R": 2, "A": 3, "O": 4, "X": 5}
BIT_OPERATIONS = {3: and_, 4: or_, 5: xor}
CAP, STEP = -1347, -2415
DRAW_DIRECTIONS = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0),
                   "E": (1, -1), "F": (1, 1), "G": (-1, 1), "H": (-1, -1)}
DRAW_COMMAND = re.compile(r"(M)\s*([+-]?\d+)\s*,\s*([+-]?\d+)|([UDLREFGHBCSNPK])\s*([+-]?\d+)?",
                          re.IGNORECASE)


def trig(function, angle):
    return Decimal(str(round(function(radians(angle % 3600 / 10)), 12)))


@dataclass
class Viewport:
    x: int
    y: int
    width: int
    height: int
    background: int = 0
    world_x: tuple = (100, 0, 1)
    world_y: tuple = (100, 0, 1)
    backing: bytes | DiskImage | None = None
    hidden: bytes | DiskImage | None = None


@dataclass
class GraphicsScreen:
    width: int = WIDTH
    height: int = HEIGHT
    color_mask: int = 15
    palette: list[str] = field(default_factory=lambda: list(VGA_PALETTE))
    pixels: bytearray = field(init=False)
    mouse_enabled: bool = False
    show_text: bool = False
    driver: ScreenDriver | None = None
    tablet: object = None
    text_fallback: object = None
    cursor_visible: bool = False
    pointer: GraphicsPointer = field(init=False)
    cursor_mask: tuple[int, int, tuple[int, ...], tuple[int, ...]] | None = None
    visible_pixels: bytearray | None = None

    def __post_init__(self):
        self.pixels = bytearray(self.width * self.height)
        self.pointer = GraphicsPointer(self.width // 2, self.height // 2, 0)
        if self.color_mask == 1:
            self.palette[1] = self.palette[15]

    def image(self, *, show_cursor=True):
        pixels = self.visible_pixels if self.visible_pixels is not None else self.pixels
        if show_cursor and self.driver is not None:
            pixels = self.driver.cursor_image(pixels)
        if not show_cursor or not self.cursor_visible or self.cursor_mask is None:
            return pixels
        hot_x, hot_y, screen_mask, cursor_mask = self.cursor_mask
        image = pixels.copy()
        x0, y0 = self.pointer.x - hot_x, self.pointer.y - hot_y
        for row, (keep, invert) in enumerate(zip(screen_mask, cursor_mask)):
            y = y0 + row
            if 0 <= y < self.height:
                for col in range(16):
                    x = x0 + col
                    if 0 <= x < self.width:
                        mask = 0x8000 >> col
                        offset = y * self.width + x
                        image[offset] = (image[offset] if keep & mask else 0) ^ (self.color_mask if invert & mask else 0)
        return image


class Flipper:
    def __init__(self, terminal, printer=None):
        self.terminal = terminal
        self.printer = printer if printer is not None else Printer(Path("flipper"))
        self.screen = GraphicsScreen()
        self.initialized = False
        self.card = self.display = self.mode = 4
        self.video_format = GRAPH_MODES[4]
        self.active_bios = 3
        self.max_x = self.max_y = 0
        self.last_ascii = 0
        self.last_scan = 0
        self.last_pointer = None
        self.mouse_bounds = None
        self.input = InputState()
        self.error = self.error_function = 0
        self.macro = b""
        self.position = Position(self)
        self.driver = ScreenDriver(self)
        self.view_file = ViewFile(self)
        self.cad = Cad(self)
        self.enter_point = None
        self.last_mouse_flags = 0
        self.cursor_type = 1
        self.custom_cursor = CURSOR_PATTERNS[9]
        self.patterns = {}
        self.fill_pattern = 0
        self.line_pattern = LINE_PATTERNS[0]
        self.xor = 0
        self.aspect = 1
        self.colors = list(range(16))
        self.view_handle = 0
        self.views = {0: Viewport(0, 0, WIDTH, HEIGHT)}
        self.picture = None
        self.picture_files = PictureFiles(self)
        self.fonts = GraphicText(self)
        self.menus = Menus(self)
        self.pages = {0: self.screen.pixels}
        self.picture_stack = []
        self.stack_initialized = False
        self.plot = Plot(self)
        self.active_point = (0, 0)
        self.print_units = 2
        self.print_status = 0
        self.print_progress = 0
        self.print_pages = {}
        self.output = PrintOutput(self, LINE_PATTERNS)

    @property
    def view(self):
        return self.views[self.view_handle]

    def failure(self, code, function, result=None):
        self.error, self.error_function = code, function
        return result

    def close(self):
        try:
            if self.output.kind is not None:
                self.output.close()
        finally:
            self.view_file.dispose()

    def read_error(self, function=False):
        result = self.error_function if function else self.error
        self.error_function = 0
        return result

    def initialize(self, numeric_buffer=None, character_buffer=None):
        if self.initialized:
            return -2
        self.plot.numeric_bytes = 6000 if numeric_buffer is None else max(0, int(numeric_buffer))
        self.plot.text_bytes = 1000 if character_buffer is None else max(0, int(character_buffer))
        self.initialized = True
        return 4

    def free_buffer(self):
        self.initialized = False
        self.plot = Plot(self)

    def set_display(self, display):
        if display in (1, 3, 4, 9):
            self.card = int(display)
            self.display = 0 if self.card == 9 else self.card

    def graph_mode(self, mode):
        if mode not in (*GRAPH_MODES, 5):
            return self.failure(6, 34, -1)
        if self.card == 9:
            formats = {5: (8, 640, 400, 1)}
        elif self.display == 1:
            formats = {1: (4, 320, 200, 3), 2: (6, 640, 200, 1), 9: (6, 640, 200, 1)}
        else:
            formats = GRAPH_MODES.copy()
            if self.display == 3:
                del formats[4]
            if self.card == 4:
                formats[9] = (17, WIDTH, HEIGHT, 1)
        if mode not in formats:
            return 0
        self.mode = int(mode)
        self.video_format = formats[mode]
        if mode in (1, 2, 3) and self.display in (3, 4):
            self.card = 3
        return self.video_format[0]

    def fullscreen(self):
        if self.output.fullscreen():
            return
        if self.terminal.graphics is self.screen:
            return
        if not self.initialized:
            raise ValueError("FSCREEN requires FLIP_INIT")
        bios, width, height, mask = self.video_format
        screen = GraphicsScreen(width, height, mask, mouse_enabled=self.screen.mouse_enabled,
                                cursor_visible=self.screen.cursor_visible, cursor_mask=self.screen.cursor_mask)
        if (width, height) == (self.screen.width, self.screen.height):
            screen.pointer = self.screen.pointer
        self.terminal.set_graphics(screen)
        self.screen = screen
        screen.tablet = self.position.tablet_pointer
        screen.text_fallback = self.driver.activate_bios_text
        self.driver.activate()
        if mask == 3:
            self.cga_palette(0, 0)
        self.pages = {0: screen.pixels}
        self.picture_stack.clear()
        self.menus.reset_video()
        self.active_bios = bios
        self.max_x, self.max_y = width - 1, height - 1
        for old_view in self.views.values():
            self.view_file.release(old_view.hidden)
            self.view_file.release(old_view.backing)
        self.views = {0: Viewport(0, 0, width, height)}
        self.view_handle = 0
        self.plot.bounds = None
        self.mouse_bounds = None
        self.active_point = (0, 0)

    def text_mode(self):
        if self.output.kind is not None:
            self.output.close()
        self.driver.deactivate()
        self.terminal.set_graphics(None)
        self.active_bios = 3

    def bios_mode(self):
        if self.terminal.graphics is self.screen:
            return self.active_bios
        return BIOS_MODE if self.terminal.graphics is not None else 3

    def color(self, value):
        value = int(value) & 15
        if self.screen.color_mask == 3:
            return (value - 1) % 3 + 1 if value else 0
        return int(bool(value)) if self.screen.color_mask == 1 else value

    def set_palette(self, index, red, green, blue):
        index = int(index)
        components = [int(value) for value in (red, green, blue)]
        if not 0 <= index < 16 or any(not 0 <= channel <= 63 for channel in components):
            raise ValueError("SET_VGAPAL requires a palette index 0–15 and RGB components 0–63")
        self.screen.palette[index] = "#" + "".join(f"{(channel * 255 + 31) // 63:02x}" for channel in components)
        self.terminal.render_graphics()

    def cga_palette(self, background, palette):
        # The original changes hardware colors only on a four-color CGA adapter.
        if self.screen.color_mask == 3:
            entries = (3, 5, 7) if palette else (2, 4, 6)
            self.screen.palette[:4] = [VGA_PALETTE[int(background) & 15], *(VGA_PALETTE[i] for i in entries)]
            self.terminal.render_graphics()

    def _inside(self, x, y):
        return 0 <= x < self.view.width and 0 <= y < self.view.height

    def _offset(self, x, y):
        return (y + self.view.y) * self.screen.width + x + self.view.x

    def _draw(self, x, y, color):
        if self._inside(x, y):
            offset = self._offset(x, y)
            self.screen.pixels[offset] = self.screen.pixels[offset] ^ color if self.xor else color

    def pixel(self, *args):
        x, y, color = self._from_active_point(args)
        if self.terminal.graphics is self.screen:
            self._draw(int(x), int(y), self.color(color))
            self.active_point = int(x), int(y)
            self.terminal.render_graphics()

    def point(self, x, y):
        x, y = int(x), int(y)
        if self.terminal.graphics is self.screen and self._inside(x, y):
            return self.screen.pixels[self._offset(x, y)]
        return -1

    def _view_rows(self, view):
        for y in range(view.y, view.y + view.height):
            start = y * self.screen.width + view.x
            yield slice(start, start + view.width)

    def _view_image(self, view):
        return b"".join(self.screen.pixels[row] for row in self._view_rows(view))

    def _view_restore(self, view, image):
        image = self.view_file.load(image)
        for index, row in enumerate(self._view_rows(view)):
            offset = index * view.width
            self.screen.pixels[row] = image[offset:offset + view.width]

    def _view_clear(self, view, color):
        blank = bytes([color]) * view.width
        for row in self._view_rows(view):
            self.screen.pixels[row] = blank

    def clear(self, color=None):
        if self.terminal.graphics is self.screen:
            self._view_clear(self.view, self.view.background if color is None else self.color(color))
            self.terminal.render_graphics()

    def view_open(self, x1, y1, x2, y2, background, save):
        if self.terminal.graphics is not self.screen:
            return 0
        x1 = max(0, (int(x1) + 7) // 8 * 8)
        x2 = min(self.max_x, int(x2) // 8 * 8 + 7)
        y1, y2 = max(0, int(y1)), min(self.max_y, int(y2))
        handle = next((index for index in range(1, 16) if index not in self.views), 0)
        if not handle or x1 > x2 or y1 > y2:
            return 0
        view = Viewport(x1, y1, x2 - x1 + 1, y2 - y1 + 1, self.color(background))
        if save:
            view.backing = self.view_file.save(self._view_image(view), view.backing)
        self._view_clear(view, view.background)
        self.views[handle] = view
        self.view_handle = handle
        self.terminal.render_graphics()
        return handle

    def _view_erase(self, view):
        if view.backing is None:
            self._view_clear(view, view.background)
        else:
            self._view_restore(view, view.backing)

    def view_close(self, handle, erase=1):
        if not handle or handle not in self.views:
            return self.failure(13, 54, 0)
        view = self.views.pop(handle)
        if erase and view.hidden is None:
            self._view_erase(view)
            self.terminal.render_graphics()
        self.view_file.release(view.hidden)
        self.view_file.release(view.backing)
        if handle == self.view_handle:
            self.view_handle = 0

    def view_swap(self, handle, hide=0):
        if handle not in self.views:
            return self.failure(13, 56, 0)
        previous = self.view_handle
        if handle != previous:
            view = self.view
            if hide and previous:
                view.hidden = self.view_file.save(self._view_image(view), view.hidden)
                self._view_erase(view)
            self.view_handle = int(handle)
            view = self.view
            if view.hidden is not None:
                if view.backing is not None:
                    view.backing = self.view_file.save(self._view_image(view), view.backing)
                self._view_restore(view, view.hidden)
                self.view_file.release(view.hidden)
                view.hidden = None
            self.terminal.render_graphics()
        return previous

    def in_view(self, handle, x, y):
        view = self.views.get(handle)
        return int(view is not None and view.x <= x < view.x + view.width
                   and view.y <= y < view.y + view.height)

    def set_world(self, xscale, yscale, xorigin, yorigin, xdir, ydir):
        if xscale and yscale == 0:
            yscale = Decimal(xscale) * (self.view.height - 1) / max(1, self.view.width - 1)
        self.view.world_x = (xscale, xorigin, xdir)
        self.view.world_y = (yscale, yorigin, ydir)

    @staticmethod
    def _coord(value, system, dimension, start, world):
        if system == 0:
            scale, origin, direction = world
            if not scale:
                return 0
            offset = floor((Decimal(value) - Decimal(origin)) * (dimension - 1) / Decimal(scale) + Decimal("0.5"))
            return dimension - 1 - offset if direction < 0 else offset
        if system == 2:
            return start + floor(Decimal(value) * (dimension - 1) / 100 + Decimal("0.5"))
        return 0

    def at_x(self, value, system):
        if system == 1:
            return self.plot.coordinate(value)
        return self._coord(value, system, self.view.width, self.view.x, self.view.world_x)

    def at_y(self, value, system):
        if system == 1:
            return self.plot.coordinate(value, vertical=True)
        return self._coord(value, system, self.view.height, self.view.y, self.view.world_y)

    @staticmethod
    def _from_pixel(value, system, dimension, start, world):
        divisor = max(1, dimension - 1)
        if system == 2:
            return Decimal(100) * (value - start) / divisor
        scale, origin, direction = world
        if direction < 0:
            return round(Decimal(dimension - 1 - value) * scale / divisor + origin, 1)
        return round(Decimal(value) * scale / divisor + origin, 1)

    def absolute_x(self, pixel, system):
        if system == 1:
            return self.plot.from_pixel(pixel)
        return self._from_pixel(pixel, system, self.view.width, self.view.x, self.view.world_x)

    def absolute_y(self, pixel, system):
        if system == 1:
            return self.plot.from_pixel(pixel, vertical=True)
        return self._from_pixel(pixel, system, self.view.height, self.view.y, self.view.world_y)

    def cap_move(self, x, y, *, references):
        values = [x, y]
        for i, current in enumerate(self.active_point):
            if i in references:
                references[i].assign(current)
                values[i] = current
        self.active_point = tuple(map(int, values))

    def _from_active_point(self, args):
        return (*self.active_point, *args[1:]) if args[0] == CAP else args

    def _endpoints(self, args):
        x1, y1, *end = self._from_active_point(args)
        if end[0] == STEP:
            _, dx, dy, color = end[:4]
            return x1, y1, x1 + dx, y1 + dy, color
        x2, y2, color = end[:3]
        return x1, y1, x2, y2, color

    def xor_mode(self, mode=None):
        if mode is not None:
            self.xor = int(bool(mode))
        return self.xor

    def palette_color(self, index, color=None):
        index = int(index)
        if not 0 <= index < len(self.colors):
            return -1
        if color is not None:
            self.colors[index] = int(color)
        return self.colors[index]

    def select_line_pattern(self, index):
        index = int(index)
        if not 0 <= index < len(LINE_PATTERNS):
            raise ValueError("PAT_SETLIN requires a pattern number 0–10")
        self.line_pattern = LINE_PATTERNS[index]

    def _line_points(self, x1, y1, x2, y2, pattern):
        steep = abs(y2 - y1) > abs(x2 - x1)
        if steep:
            x1, y1, x2, y2 = y1, x1, y2, x2
        if x1 > x2:
            x1, y1, x2, y2 = x2, y2, x1, y1
        span, rise = x2 - x1, abs(y2 - y1)
        direction = 1 if y2 >= y1 else -1
        limit = self.view.height if steep else self.view.width
        for x in range(max(0, x1), min(limit - 1, x2) + 1):
            step = x - x1
            if pattern & (0x8000 >> (step % 16)):
                offset = (2 * rise * step + span) // (2 * span) if span else 0
                y = y1 + direction * offset
                point = (y, x) if steep else (x, y)
                if self._inside(*point):
                    yield point

    def line(self, *args):
        x1, y1, x2, y2, color = self._endpoints(args)
        if self.terminal.graphics is self.screen:
            color = self.color(color)
            vector = self.output.begin_line(x1, y1, x2, y2, color)
            for x, y in self._line_points(int(x1), int(y1), int(x2), int(y2), self.line_pattern):
                self._draw(x, y, color)
            self.active_point = int(x2), int(y2)
            self.terminal.render_graphics()
            if vector:
                self.output.end_vector()

    def polyline(self, *args):
        x, y, points, color = self._from_active_point(args)
        if self.terminal.graphics is not self.screen:
            return
        if len(points) < 4 or len(points) % 2:
            raise ValueError("FPOLY_LINE requires an even array of at least four coordinates")
        x, y, color = int(x), int(y), self.color(color)
        vertices = [(x + int(dx), y + int(dy)) for dx, dy in zip(points[::2], points[1::2])]
        self._stroke_shape(vertices, color, closed=bool(self.fill_pattern))
        self.active_point = vertices[-1]

    def _stroke_shape(self, vertices, color, *, closed):
        vector = self.output.begin_shape(vertices, color, closed=closed)
        if closed and vertices[-1] != vertices[0]:
            vertices.append(vertices[0])
        edges = list(zip(vertices, vertices[1:]))
        if closed and self.fill_pattern:
            pattern = self._fill_colors(self.fill_pattern, color)
            outline = {point for start, end in edges
                       for point in self._line_points(*start, *end, LINE_PATTERNS[0])}
            top = max(0, min(y for _, y in vertices))
            bottom = min(self.view.height, max(y for _, y in vertices))
            for row in range(top, bottom):
                crossings = sorted(x1 + (row - y1) * (x2 - x1) / (y2 - y1)
                                   for (x1, y1), (x2, y2) in edges
                                   if min(y1, y2) <= row < max(y1, y2))
                for left, right in zip(crossings[::2], crossings[1::2]):
                    for column in range(max(0, ceil(left)), min(self.view.width, ceil(right))):
                        if (column, row) not in outline:
                            self._fill_pixel(column, row, pattern)
        outline = {point for start, end in edges
                   for point in self._line_points(*start, *end, self.line_pattern)}
        for column, row in outline:
            self._draw(column, row, color)
        self.terminal.render_graphics()
        if vector:
            self.output.end_vector()

    def pie_aspect(self, ratio=None):
        if ratio is not None:
            self.aspect = ratio
        return self.aspect

    def polar_line(self, *args):
        x, y, radius, angle, color = self._from_active_point(args)
        angle = radians(angle % 3600 / 10)
        x, y = int(x), int(y)
        radius = float(radius)
        self.line(x, y, x + round(radius * cos(angle)),
                  y - round(radius * float(self.aspect) * sin(angle)), color)

    def oval(self, *args):
        x, y, x_radius, y_radius, color = self._from_active_point(args)
        x, y, a, b = map(int, (x, y, x_radius, y_radius))
        if self.terminal.graphics is not self.screen or not (0 < a <= 32767 and 0 < b <= 32767):
            return
        color = self.color(color)
        a_squared, b_squared = a * a, b * b
        dx, dy = -a, 0
        error = (2 * dx + 1) * b_squared + a_squared
        outline = {}
        while dx <= 0:
            outline.setdefault(dy, []).append(-dx)
            twice_error = 2 * error
            if twice_error >= (2 * dx + 1) * b_squared:
                dx += 1
                error += (2 * dx + 1) * b_squared
            if twice_error <= (2 * dy + 1) * a_squared:
                dy += 1
                error += (2 * dy + 1) * a_squared
        for offset in range(dy + 1, b + 1):
            outline[offset] = [0]
        pattern = self._fill_colors(self.fill_pattern, color)
        for dy, offsets in outline.items():
            rows = {y - dy, y + dy}
            columns = {x + sign * dx for dx in offsets for sign in (-1, 1)}
            for row in rows:
                if not 0 <= row < self.view.height:
                    continue
                if self.fill_pattern:
                    for column in range(max(0, min(columns) + 1), min(self.view.width, max(columns))):
                        if column not in columns:
                            self._fill_pixel(column, row, pattern)
                for column in columns:
                    self._draw(column, row, color)
        self.terminal.render_graphics()

    def circle(self, *args):
        x, y, radius, color = self._from_active_point(args)
        self.oval(x, y, radius, radius, color)

    def oval_arc(self, *args, closed=False, sector=False):
        x, y, a, b, start, extent, color = self._from_active_point(args)
        if self.terminal.graphics is not self.screen or not (0 < a <= 32767 and 0 < b <= 32767):
            return
        x, y, a, b = map(int, (x, y, a, b))
        start = radians(start % 3600 / 10)
        span = radians(min(3600, max(0, extent)) / 10)
        segments = min(3600, max(1, ceil(span * max(a, b))))
        points = []
        for index in range(segments + 1):
            angle = start + span * index / segments
            point = x + round(a * cos(angle)), y - round(b * sin(angle))
            if not points or point != points[-1]:
                points.append(point)
        if sector:
            points.append((x, y))
        if len(points) > 1:
            self._stroke_shape(points, self.color(color), closed=closed or sector)
        else:
            self.pixel(*points[0], color)

    def circle_arc(self, *args, closed=False, sector=False):
        x, y, radius, start, extent, color = self._from_active_point(args)
        self.oval_arc(x, y, radius, radius, start, extent, color, closed=closed, sector=sector)

    def draw_commands(self, text):
        color, scale = 7, 4
        blank, reset = False, False
        previous_pattern, previous_xor = self.line_pattern, self.xor
        local = self.active_point
        try:
            remaining = text.strip().strip("|").upper()
            while remaining.strip():
                match = DRAW_COMMAND.match(remaining.lstrip())
                if match is None:
                    return
                remaining = remaining.lstrip()[match.end():]
                move, x, y, command, number = match.groups()
                if move or command in DRAW_DIRECTIONS:
                    if move and not x.startswith(("+", "-")) and not y.startswith(("+", "-")):
                        target = int(x), int(y)
                    else:
                        if move:
                            dx, dy = int(x), int(y)
                        else:
                            sx, sy = DRAW_DIRECTIONS[command]
                            distance = int(number) if number is not None else 1
                            dx, dy = sx * distance, sy * distance
                        target = local[0] + dx * scale // 4, local[1] + dy * scale // 4
                    if not blank:
                        self.line(*local, *target, color)
                    if not reset:
                        local = target
                    blank, reset = False, False
                elif command == "C" and number is not None:
                    color = int(number)
                elif command == "S" and number is not None:
                    scale = int(number)
                elif command == "P" and number is not None:
                    self.select_line_pattern(int(number))
                elif command == "K":
                    self.xor = 1
                elif command == "B":
                    blank = True
                elif command == "N":
                    reset = True
        finally:
            self.active_point = local
            self.line_pattern, self.xor = previous_pattern, previous_xor

    def edit_pattern(self, index, rows, foreground=None, background=None):
        index = int(index)
        if not 2 <= index <= 10 or len(rows) != 8:
            raise ValueError("PAT_EDFILL requires pattern 2–10 and eight bytes")
        self.patterns[index] = tuple(int(row) & 255 for row in rows), foreground, background

    def select_pattern(self, index):
        index = int(index)
        if not 0 <= index < len(FILL_PATTERNS):
            raise ValueError("PAT_SETFIL requires a pattern number 0–10")
        self.fill_pattern = index

    def _fill_colors(self, pattern, color):
        if pattern is None:
            pattern = 1
        if not 0 <= pattern < len(FILL_PATTERNS):
            raise ValueError("Fill pattern must be 0–10")
        rows, foreground, background = self.patterns.get(pattern, (FILL_PATTERNS[int(pattern)], None, None))
        return (rows, color if foreground is None else self.color(foreground),
                None if background is None else self.color(background))

    def _fill_pixel(self, x, y, pattern):
        rows, foreground, background = pattern
        value = foreground if rows[y % 8] & (0x80 >> (x % 8)) else background
        if value is not None:
            self._draw(x, y, value)

    def box(self, *args):
        x1, y1, x2, y2, color = self._endpoints(args)
        if self.terminal.graphics is not self.screen:
            return
        left, right = sorted((int(x1), int(x2)))
        top, bottom = sorted((int(y1), int(y2)))
        color = self.color(color)
        corners = [(left, top), (right, top), (right, bottom), (left, bottom)]
        vector = self.output.begin_shape(corners, color, closed=True)
        pattern = self._fill_colors(self.fill_pattern, color)
        for y in range(max(0, top), min(self.view.height - 1, bottom) + 1):
            for x in range(max(0, left), min(self.view.width - 1, right) + 1):
                if x in (left, right) or y in (top, bottom):
                    self._draw(x, y, color)
                elif self.fill_pattern:
                    self._fill_pixel(x, y, pattern)
        self.active_point = int(x2), int(y2)
        self.terminal.render_graphics()
        if vector:
            self.output.end_vector()

    def fill_area(self, x, y, color, boundary, pattern=1):
        x, y = int(x), int(y)
        if self.terminal.graphics is not self.screen or not self._inside(x, y):
            return
        boundary = self.color(boundary)
        pattern = self._fill_colors(pattern, self.color(color))
        width, height = self.view.width, self.view.height
        pixels = self.screen.pixels
        visited = bytearray(width * height)
        pending = [y * width + x]
        while pending:
            offset = pending.pop()
            y, x = divmod(offset, width)
            if visited[offset] or pixels[self._offset(x, y)] == boundary:
                continue
            visited[offset] = 1
            self._fill_pixel(x, y, pattern)
            if x:
                pending.append(offset - 1)
            if x + 1 < width:
                pending.append(offset + 1)
            if y:
                pending.append(offset - width)
            if y + 1 < height:
                pending.append(offset + width)
        self.terminal.render_graphics()

    def _capture(self, x1, y1, x2, y2):
        x1, y1 = max(0, int(x1)), max(0, int(y1))
        x2, y2 = min(self.view.width - 1, int(x2)), min(self.view.height - 1, int(y2))
        if x1 > x2 or y1 > y2 or self.terminal.graphics is not self.screen:
            return None
        width, height = x2 - x1 + 1, y2 - y1 + 1
        pixels = self.screen.pixels
        return Raster(width, height, b"".join(
            pixels[offset:offset + width]
            for offset in (self._offset(x1, y) for y in range(y1, y2 + 1))
        ))

    def _blit(self, x, y, image, action):
        if image is None or self.terminal.graphics is not self.screen:
            return
        x, y = int(x), int(y)
        combine = BIT_OPERATIONS.get(action)
        pixels = self.screen.pixels
        for row in range(max(0, -y), min(image.height, self.view.height - y)):
            for column in range(max(0, -x), min(image.width, self.view.width - x)):
                source = self.color(image.pixels[row * image.width + column])
                offset = self._offset(x + column, y + row)
                if combine is not None:
                    source = combine(pixels[offset], source)
                elif action == 2:
                    source ^= self.screen.color_mask
                pixels[offset] = source
        self.terminal.render_graphics()

    def picture_get(self, x1, y1, x2, y2):
        self.picture = self._capture(x1, y1, x2, y2)

    def picture_put(self, x, y, action):
        if action in PICTURE_OPERATIONS.values():
            self._blit(x, y, self.picture, action)

    def picture_free(self):
        self.picture = None

    def init_video(self, used_pages, memory, reserved=None):
        self.stack_initialized = True
        self.picture_stack.clear()

    def push_picture(self, x, y, width, height):
        x, y, width, height = map(int, (x, y, width, height))
        if len(self.picture_stack) < 10:
            image = self._capture(x, y, x + width - 1, y + height - 1)
            if image is not None:
                self.picture_stack.append((max(0, x), max(0, y), image))

    def pop_picture(self):
        if not self.picture_stack:
            return self.failure(35 if self.stack_initialized else 38, 82)
        if self.picture_stack and self.terminal.graphics is self.screen:
            x, y, image = self.picture_stack.pop()
            self._blit(x, y, image, 1)

    def _page(self, index):
        if index not in self.pages:
            self.pages[index] = bytearray(self.screen.width * self.screen.height)
        return self.pages[index]

    def video_page(self, visible, writable):
        if (self.terminal.graphics is self.screen and
                0 <= visible < 8 and 0 <= writable < 8):
            self.screen.visible_pixels = self._page(int(visible))
            self.screen.pixels = self._page(int(writable))
            self.terminal.render_graphics()

    def copy_page(self, source, destination):
        if self.terminal.graphics is self.screen and 0 <= source < 8 and 0 <= destination < 8:
            self._page(int(destination))[:] = self._page(int(source))
            self.terminal.render_graphics()

    def pcx_header(self, name, target):
        if not isinstance(target, list) or len(target) < 12:
            raise ValueError("PCX_HEADER requires an array with at least twelve elements")
        try:
            with data_path(FilePaths.native(name.strip()), ".PCX").open("rb") as stream:
                target[:12] = pcx_header(stream)
        except (OSError, ValueError):
            pass

    def pcx_put(self, x, y, action, name):
        action = PICTURE_OPERATIONS.get(action.upper())
        if action is None or self.terminal.graphics is not self.screen:
            return 0
        try:
            with data_path(FilePaths.native(name.strip()), ".PCX").open("rb") as stream:
                image = pcx_image(stream)
        except (OSError, ValueError):
            return 0
        self._blit(x, y, image, action)
        return 1

    def printer_scale(self, units):
        if units not in (1, 2, 3):
            raise ValueError("PRT_SCALE requires centimeters (1), inches (2) or absolute scale (3)")
        self.print_units = int(units)

    def printer_area(self, x1, y1, x2, y2, width, height, left, top):
        self.print_progress = 0
        if self.output.escape:
            self.output.escape = self.print_status = 0
            return
        image = self._capture(x1, y1, x2, y2)
        if image is None or min(width, height, left, top) < 0:
            self.print_status = 2
            return 0
        image, palette = self.output.prepare_raster(image)
        ratio = self.output.image_aspect(image)
        width, height, left, top = map(float, (width, height, left, top))
        if self.print_units == 3:
            width, height = width * image.width / 100, height * image.height / 100
            left, top = left / 100, top / 100
        else:
            points = 72 / (254 if self.print_units == 1 else 100)
            width, height, left, top = width * points, height * points, left * points, top * points
        if not width and not height:
            width, height = image.width, image.height
        elif not width:
            width = height * ratio
        elif not height:
            height = width / ratio
        page_width, page_height = max(595, ceil(left + width)), max(842, ceil(top + height))
        target = self.output.raster_path or self.printer.path
        if target == self.printer.default:
            target = target.with_suffix(".ps")
        target = target.resolve()
        try:
            self.output.append_raster(target, image, palette, page_width, page_height, width, height, left, top)
        except OSError:
            self.print_status = 3
            return 0
        self.print_status = 0
        self.print_progress = 100
        return 1

    def printer_screen(self, width, height, left, top):
        self.printer_area(0, 0, self.view.width - 1, self.view.height - 1, width, height, left, top)

    def mouse_reset(self):
        self.screen.mouse_enabled = True
        self.screen.cursor_visible = False
        self.screen.pointer = GraphicsPointer(self.screen.width // 2, self.screen.height // 2, 0)
        self.mouse_bounds = None
        self.input.region = self.input.region_at(self.screen.pointer)
        self.input.mask = 0x7F
        self.input.movement = False
        self.input.mouse_flags = 0
        self._use_region_cursor()
        return 3

    def mouse_halt(self):
        self.screen.mouse_enabled = self.screen.cursor_visible = False
        self.input.mouse_deadline = None
        self.terminal.render_graphics()

    def mouse_regions(self, count):
        self.input.region_init(count)
        self._use_region_cursor()

    def region_set(self, region, *values):
        self.input.region_set(region, *values)
        self._use_region_cursor()

    def regions_enabled(self, enabled):
        self.input.toggle_regions(enabled)
        self.input.region = self.input.region_at(self.screen.pointer)
        self._use_region_cursor()

    def cursor_define(self, x, y, screen, cursor):
        if len(screen) != 16 or len(cursor) != 16:
            raise ValueError("CUR_DEFINE requires two 16-row masks")
        self.custom_cursor = int(x), int(y), tuple(map(int, screen)), tuple(map(int, cursor))
        self._use_region_cursor()

    def mouse_cursor(self, cursor):
        if cursor in CURSOR_PATTERNS:
            self.cursor_type = int(cursor)
            self._use_region_cursor()

    def _use_region_cursor(self):
        region = self.input.regions.get(self.input.region)
        cursor = region.cursor if region and self.input.regions_on else self.cursor_type
        self.screen.cursor_mask = self.custom_cursor if cursor == 9 else CURSOR_PATTERNS.get(cursor)
        self.terminal.render_graphics()

    def cursor_on(self):
        self.screen.cursor_visible = self.screen.mouse_enabled
        self.terminal.render_graphics()

    def cursor_off(self):
        self.screen.cursor_visible = False
        self.terminal.render_graphics()

    def mouse_move(self, x, y):
        if self.screen.mouse_enabled:
            pointer = GraphicsPointer(
                min(max(int(x), 0), self.screen.width - 1),
                min(max(int(y), 0), self.screen.height - 1),
                self.screen.pointer.buttons,
            )
            self.input.pointer(self.screen.pointer, pointer)
            self.screen.pointer = pointer
            self.input.region = self.input.region_at(pointer)
            self.position.display()
            self._use_region_cursor()

    def mouse_window(self, x1, y1, x2, y2):
        x1, x2 = sorted((int(x1), int(x2)))
        y1, y2 = sorted((int(y1), int(y2)))
        self.mouse_bounds = (max(0, min(self.max_x, x1)), max(0, min(self.max_y, y1)),
                             max(0, min(self.max_x, x2)), max(0, min(self.max_y, y2)))

    def key_button(self, buttons=None):
        if buttons is None:
            return self.last_pointer.buttons if self.last_pointer else 0
        if buttons == 9:
            return int(self.last_scan == 214)
        return int(self.last_pointer is not None and buttons == self.last_pointer.buttons + 1)

    def mouse_mask(self, mask):
        self.input.mask = int(mask) & 0x7F

    def key_scale(self, vertical=False):
        if self.last_pointer is None:
            return 0
        if vertical:
            return self.absolute_y(self.last_pointer.y - self.view.y, 0)
        return self.absolute_x(self.last_pointer.x - self.view.x, 0)

    def _pointer_event(self, pointer):
        if self.mouse_bounds is not None:
            left, top, right, bottom = self.mouse_bounds
            pointer = GraphicsPointer(min(max(pointer.x, left), right),
                                      min(max(pointer.y, top), bottom), pointer.buttons)
        if pointer.buttons & 2 and not self.screen.pointer.buttons & 2:
            pointer = self.position.snap(pointer, self.input.region_at(pointer))
        self.input.pointer(self.screen.pointer, pointer)
        self.screen.pointer = pointer
        region = self.input.region_at(pointer)
        if region != self.input.region:
            self.last_ascii = self.input.region
            self.input.region = region
            self.last_scan = 214
            self._use_region_cursor()
            category = 8
        else:
            self.last_ascii = self.last_scan = 0
            category = 4 if self.input.mouse_flags & self.input.mask else 0
        self.position.display()
        self.last_pointer = pointer
        self.last_mouse_flags = self.input.mouse_flags
        self.input.key_flags = 0
        self.input.tick = bios_time()
        if self.menus.pointer(pointer.x, pointer.y, bool(self.input.mouse_flags & self.input.mask & 2)):
            self.last_ascii = self.last_scan = 0
            return 32
        # A menu opened by a button press stays up during release and motion.
        if self.menus.tracking_popup is not None and not pointer.buttons:
            return 0
        if category == 4 and self.cad.hot_view == self.view_handle and self.cad.find_near():
            self.menus.last_item = self.cad.hot_number
            return 64
        return category

    def key_macro(self, text):
        self.macro = text.encode("cp437", errors="replace").split(b"\0", 1)[0]

    def key_press(self):
        if self.macro:
            self.last_ascii, self.macro = self.macro[0], self.macro[1:]
            self.last_scan = 1
            self.last_pointer = None
            self.input.key_flags = self.last_mouse_flags = 0
            self.input.tick = bios_time()
            return 514
        while True:
            if self.input.pending():
                scheduled = self.input.scheduled()
                if scheduled:
                    self.input.tick = bios_time()
                    self.last_ascii, self.last_scan = (self.input.tick, 217) if scheduled == 16 else (0, 0)
                    self.last_pointer = self.screen.pointer if scheduled == 4 else None
                    self.input.key_flags = self.last_mouse_flags = 0
                    return scheduled
                event = self.terminal.poll_event()
                if event is None:
                    sleep(0.01)
                    continue
            else:
                event = next(self.terminal.events(), None)
                if event is None:
                    raise ValueError("Input ended while Flipper was waiting for an event")
            key, code = event
            if isinstance(key, GraphicsPointer):
                category = self._pointer_event(key)
                if category:
                    return category
                continue
            self.last_pointer = None
            self.last_mouse_flags = 0
            self.input.tick = bios_time()
            self.input.key_flags = (4 if key.startswith("ctrl-") else 8 if key.startswith("alt-") else 0)
            control_letter = key.startswith("ctrl-") and len(key) == 6
            self.last_ascii = ASCII_KEYS.get(key, code if len(key) == 1 or control_letter else 0)
            scan_key = key.lower().translate(UNSHIFTED)
            if len(scan_key) > 1 and scan_key.startswith(("alt-", "ctrl-")):
                scan_key = scan_key.split("-", 1)[1]
            self.last_scan = SCAN_CODES.get(scan_key, 0)
            if self.menus.key(self.last_ascii, self.last_scan):
                return 32
            region = self.input.region_key(self.last_scan)
            if region:
                self.last_ascii = self.input.region
                self.last_scan = 214
                self.input.region = region
                self._use_region_cursor()
                return 8
            return 2


FLIPPER_REFERENCE_FUNCTIONS = {
    "SHAD_TABLE",
    "GRF_COLORS", "MARK_SIZE", "POS_REFER", "POS_SIZE", "BUFF_LIMIT", "CAP_MOVE", "FONT_COLOR", "FONT_MAGNI", "FONT_UNDER", "SAY_FIXED", "SET_AREA",
}


def x_axis(attribute):
    return lambda flipper, value=None: flipper.plot.axis_option(attribute, 0, value)


def y_axis(attribute):
    return lambda flipper, value=None, side=1: flipper.plot.axis_option(attribute, side, value)


def axis_result(attribute, axis):
    return lambda flipper: getattr(flipper.plot.axes[axis], attribute)


AXIS_OPTIONS = {
    "MAN": "manual", "MIN": "minimum", "MAX": "maximum", "INC": "increment", "DEC": "decimals",
    "SIZE": "width", "TICK": "ticks", "GONE": "gone", "REV": "reverse",
}


FLIPPER_FUNCTIONS = {
    **CAD_FUNCTIONS, **CHART_FUNCTIONS,
    **OUTPUT_FUNCTIONS,
    "RET_ERROR": Flipper.read_error, "RET_ERRFUN": lambda f: f.read_error(function=True),
    "FCOLOR": Flipper.cga_palette, "SET_DISPLY": Flipper.set_display,
    "RET_DISPLY": lambda f: f.display, "RET_CARD": lambda f: f.card,
    "VW_FLOPEN": lambda f, name: f.view_file.open(name), "VW_FLCLOSE": lambda f: f.view_file.close(),
    "DRV_SETUP": lambda f, *args: f.driver.setup(*args),
    "DRV_SIZE": lambda f, *args: f.driver.size(*args),
    "DRV_FONT": lambda f, handle=None: f.driver.select_font(handle),
    "DRV_SCROLL": lambda f: f.driver.read_scrolls(), "DRV_CURSOR": lambda f, *args: f.driver.cursor(*args),
    "DRV_WRITE": lambda f, snapshot: f.driver.write(snapshot),
    "KEY_MACRO": Flipper.key_macro,
    "IS_POS_REL": lambda f: int(f.position.origin is not None),
    "POS_REFER": lambda f, *args, **kw: f.position.reference(*args, **kw),
    "POS_ABS": lambda f, value: setattr(f.position, "absolute", bool(value)),
    "POS_SIZE": lambda f, *args, **kw: f.position.size(*args, **kw),
    "POS_DEC": lambda f: f.position.decimals, "POS_WIDE": lambda f: f.position.width,
    "POS_HORZ": lambda f: f.position.coordinate(False), "POS_VERT": lambda f: f.position.coordinate(True),
    "POS_ATTR": lambda f, *args: f.position.attr(*args),
    "POS_COLOR": lambda f, fg, bg: setattr(f.position, "colors", (int(fg), int(bg))),
    "POS_ONOFF": lambda f, *args: f.position.enable(*args), "POS_SNAP": lambda f, *args: f.position.snap_setting(*args),
    "REGN_SNAP": lambda f, handle: setattr(f.position, "snap_view", int(handle)),
    "TAB_MODE": lambda f, *args: f.position.tablet_mode(*args),
    "TAB_RESIZE": lambda f, *args: f.position.tablet_size(*args),
    "FLIP_INIT": Flipper.initialize, "GRAPHMODE": Flipper.graph_mode,
    "FREE_BUF": Flipper.free_buffer,
    "INITDATA": lambda flipper, columns: flipper.plot.initialize(columns),
    "STORE_DATA": lambda flipper, *args: flipper.plot.append(*args),
    "STORE_VAL": lambda flipper, *args: flipper.plot.value(*args),
    "RET_COUNT": lambda flipper: len(flipper.plot.rows),
    "RET_MIN": lambda flipper, column: flipper.plot.statistics(column, min),
    "RET_MAX": lambda flipper, column: flipper.plot.statistics(column, max),
    "RET_TOTAL": lambda flipper, column: flipper.plot.statistics(column, sum),
    "AUTO_SCALE": lambda flipper, *args: flipper.plot.auto_scale(*args),
    "BUFF_LIMIT": lambda flipper, *args, **kwargs: flipper.plot.buffer_limit(*args, **kwargs),
    "RET_XLOW": lambda flipper: flipper.plot.scale_value(0), "RET_XUP": lambda flipper: flipper.plot.scale_value(1),
    "RET_YLOW": lambda flipper: flipper.plot.scale_value(2), "RET_YUP": lambda flipper: flipper.plot.scale_value(3),
    "SET_TYPE": lambda flipper, *args: flipper.plot.type(*args),
    "SET_COLOR": lambda flipper, *args: flipper.plot.color(*args),
    "SET_AREA": lambda flipper, *args, **kwargs: flipper.plot.set_area(*args, **kwargs),
    "SET_BOXOFF": lambda flipper, value=None: flipper.plot.option("frame", value),
    "SET_BARPER": lambda flipper, value=None: flipper.plot.set_bar_width(value),
    "SET_GRID": lambda flipper, *args: flipper.plot.set_grid(*args),
    "SET_LN_PAT": lambda flipper, *args: flipper.plot.series_pattern(*args),
    "SET_YSIDE": lambda flipper, *args: flipper.plot.series_side(*args),
    "HISTOGRAM": lambda flipper, value=None: flipper.plot.option("histogram", value),
    "G_LABEL": lambda flipper, value=None: flipper.plot.option("title", value),
    "X_LABEL": x_axis("label"), "Y_LABEL": y_axis("label"),
    **{f"SET_X{suffix}": x_axis(attribute) for suffix, attribute in AXIS_OPTIONS.items()},
    **{f"SET_Y{suffix}": y_axis(attribute) for suffix, attribute in AXIS_OPTIONS.items()},
    "RET_XINC": axis_result("step", 0), "RET_YINC": axis_result("step", 1),
    "RET_XSTEP": axis_result("count", 0), "RET_YSTEP": axis_result("count", 1),
    "RET_XDEC": axis_result("decimals", 0), "RET_YDEC": axis_result("decimals", 1),
    "RET_XSIZE": axis_result("width", 0), "RET_YSIZE": axis_result("width", 1),
    "HORZ_LINE": lambda flipper, *args: flipper.plot.reference_line(*args),
    "VERT_LINE": lambda flipper, *args: flipper.plot.reference_line(*args, vertical=True),
    "PLOT": lambda flipper, *args: flipper.plot.draw(*args),
    "PIE": lambda flipper, *args: flipper.plot.pie(*args),
    "PIE_LABEL": lambda flipper, value=None: flipper.plot.option("pie_label", value),
    "PIE_COLORS": lambda flipper, value=None: flipper.plot.option("pie_colors", value),
    "PIE_EXPLOD": lambda flipper, value=None: flipper.plot.option("pie_explode", value),
    "PIE_ROTATE": lambda flipper, value=None: flipper.plot.option("pie_rotation", value),
    "PIE_STYLE": lambda flipper, value=None: flipper.plot.option("pie_styles", value),
    "REGRESS": lambda flipper, *args: flipper.plot.regress(*args),
    "RET_SLOPE": lambda flipper: flipper.plot.slope,
    "RET_YINTER": lambda flipper: flipper.plot.intercept,
    "RET_R": lambda flipper: flipper.plot.correlation,
    "RET_COEF": lambda flipper: flipper.plot.correlation ** 2,
    "SCI_NOT": lambda flipper, value: flipper.plot.scientific(value),
    "RET_EXPON": lambda flipper: flipper.plot.exponent,
    "FSCREEN": Flipper.fullscreen, "TEXTMODE": Flipper.text_mode, "RET_BIOS": Flipper.bios_mode,
    "GRMAX_X": lambda flipper: flipper.max_x, "GRMAX_Y": lambda flipper: flipper.max_y,
    "VIEW_OPEN": Flipper.view_open, "VIEW_SWAP": Flipper.view_swap, "VIEW_CLOSE": Flipper.view_close,
    "VIEW_CURR": lambda flipper: flipper.view_handle, "IN_VIEW": Flipper.in_view,
    "VIEW_WIDE": lambda flipper: flipper.view.width, "VIEW_HIGH": lambda f: f.output.view_height(),
    "VIEW_XMIN": lambda flipper: flipper.view.x, "VIEW_YMIN": lambda flipper: flipper.view.y,
    "SET_WORLD": Flipper.set_world, "ATX": Flipper.at_x, "ATY": Flipper.at_y,
    "ABS_TO_X": Flipper.absolute_x, "ABS_TO_Y": Flipper.absolute_y,
    "WLD_XSCALE": lambda flipper: flipper.view.world_x[0], "WLD_YSCALE": lambda flipper: flipper.view.world_y[0],
    "WLD_XORG": lambda flipper: flipper.view.world_x[1], "WLD_YORG": lambda flipper: flipper.view.world_y[1],
    "WLD_XDIR": lambda flipper: flipper.view.world_x[2], "WLD_YDIR": lambda flipper: flipper.view.world_y[2],
    "SET_VGAPAL": Flipper.set_palette, "SET_PAL": Flipper.palette_color,
    "FPSET": Flipper.pixel, "FPOINT": Flipper.point, "CLS_SCREEN": Flipper.clear,
    "SET_XOR": Flipper.xor_mode, "FLINE": Flipper.line, "PLINE": Flipper.polar_line,
    "CAP_MOVE": Flipper.cap_move, "FDRAW": Flipper.draw_commands,
    "SINE": lambda flipper, angle: trig(sin, angle), "COSINE": lambda flipper, angle: trig(cos, angle),
    "ARCTANGENT": lambda flipper, x, y: round(degrees(atan2(y, x)) * 10) % 3600,
    "FPOLY_LINE": Flipper.polyline, "FPOLYLINE": Flipper.polyline,
    "FCIRCLE": Flipper.circle, "FOVAL": Flipper.oval, "PIE_ASPECT": Flipper.pie_aspect,
    "FCIRCL_ARC": Flipper.circle_arc, "FOVAL_ARC": Flipper.oval_arc,
    "FCIRC_CLOS": lambda flipper, *args: flipper.circle_arc(*args, closed=True),
    "FOVAL_CLOS": lambda flipper, *args: flipper.oval_arc(*args, closed=True),
    "FPIE_OVAL": lambda flipper, *args: flipper.oval_arc(*args, sector=True),
    "FPIE": lambda flipper, *args: flipper.circle_arc(*args, sector=True),
    "FILLAREA": Flipper.fill_area, "PAINTAREA": Flipper.fill_area,
    "PIC_GET": Flipper.picture_get, "PIC_PUT": Flipper.picture_put, "PIC_FREE": Flipper.picture_free,
    "INIT_VIDEO": Flipper.init_video, "PUSH_PIC": Flipper.push_picture, "POP_PIC": Flipper.pop_picture,
    "VIDEO_PAGE": Flipper.video_page, "COPY_VPAGE": Flipper.copy_page,
    "FPIC_CREAT": lambda flipper, *args: flipper.picture_files.create(*args),
    "FPIC_OPEN": lambda flipper, name: flipper.picture_files.open(name),
    "FPIC_CLOSE": lambda flipper, handle: flipper.picture_files.close(handle),
    "FPIC_GET": lambda flipper, *args: flipper.picture_files.capture(*args),
    "FPIC_PUT": lambda flipper, *args: flipper.picture_files.display(*args),
    "FPIC_DEL": lambda flipper, *args: flipper.picture_files.delete(*args),
    "FPIC_PACK": lambda flipper, *args: flipper.picture_files.pack(*args),
    "RET_FSIZE": lambda flipper, handle: flipper.picture_files.size(handle),
    "RET_PICTYP": lambda flipper, handle: flipper.picture_files.kind(handle),
    "IS_FINDEX": lambda flipper, *args: flipper.picture_files.occupied(*args),
    "PCX_TO_PIC": lambda flipper, *args: flipper.picture_files.import_pcx(*args),
    "PIC_TO_PCX": lambda flipper, *args: flipper.picture_files.export_pcx(*args),
    "FONT_OPEN": lambda flipper, name: flipper.fonts.open(name),
    "FONT_NEW": lambda flipper, handle: flipper.fonts.select(handle),
    "FONT_CURR": lambda flipper: flipper.fonts.current,
    "FONT_CLOSE": lambda flipper, handle: flipper.fonts.close(handle),
    "FONT_SIZE": lambda flipper, handle: flipper.fonts.size(handle),
    "FONT_SPACE": lambda flipper, handle, value=None: flipper.fonts.attribute(handle, "spacing", value),
    "FONT_ALIGN": lambda flipper, handle, value=None: flipper.fonts.attribute(handle, "alignment", value),
    "FONT_ROTAT": lambda flipper, handle, value=None: flipper.fonts.attribute(handle, "rotation", value),
    "FONT_COLOR": lambda flipper, *args, **kwargs: flipper.fonts.colors(*args, **kwargs),
    "FONT_MAGNI": lambda flipper, *args, **kwargs: flipper.fonts.magnify(*args, **kwargs),
    "FONT_UNDER": lambda flipper, *args, **kwargs: flipper.fonts.set_underline(*args, **kwargs),
    "FRET_TYPE": lambda flipper, *args: flipper.fonts.type(*args),
    "LINE_LEN": lambda flipper, *args: flipper.fonts.length(*args),
    "LINE_DIR": lambda flipper, value=None: flipper.fonts.line_attribute("direction", value),
    "LINE_JUST": lambda flipper, value=None: flipper.fonts.line_attribute("justification", value),
    "LINE_UNDER": lambda flipper, value=None: flipper.fonts.line_attribute("underline_enabled", value),
    "SAY_FIXED": lambda flipper, *args, **kwargs: flipper.fonts.fixed(*args, **kwargs),
    "SAY_TEXT": lambda flipper, *args: flipper.fonts.say(*args),
    "SAY_FMT": lambda flipper, text: flipper.fonts.format(text),
    "SET_SAYERR": lambda flipper, value=None: flipper.fonts.line_attribute("say_errors", value),
    "GET_COLOR": lambda flipper, *args: flipper.fonts.set_get_colors(*args),
    "GET_CURSOR": lambda flipper, value=None: flipper.fonts.line_attribute("get_caret", value),
    "IS_CURSOR": lambda flipper: bool(flipper.fonts.get_caret),
    "GET_COL": lambda flipper: flipper.fonts.position[0],
    "GET_ROW": lambda flipper: flipper.fonts.position[1],
    "GET_SAY": lambda flipper, *args: flipper.fonts.get_say(*args),
    "GET_GET": lambda flipper, *args: flipper.fonts.get_edit(*args),
    "PCX_HEADER": Flipper.pcx_header, "FPCX_PUT": Flipper.pcx_put,
    "PRT_AREA": Flipper.printer_area, "PRT_SCREEN": Flipper.printer_screen,
    "PRT_SCALE": Flipper.printer_scale, "PRT_STAT": lambda flipper, reporting=None: flipper.print_status,
    "RET_PRTDN": lambda flipper: flipper.print_progress,
    "PAT_SETLIN": Flipper.select_line_pattern,
    "PAT_EDFILL": Flipper.edit_pattern, "PAT_SETFIL": Flipper.select_pattern, "FBOX": Flipper.box,
    "MS_RESET": Flipper.mouse_reset, "MS_HALT": Flipper.mouse_halt, "REGN_INIT": Flipper.mouse_regions,
    "REGN_SET": Flipper.region_set,
    "REGN_ON": lambda flipper: flipper.regions_enabled(True),
    "REGN_OFF": lambda flipper: flipper.regions_enabled(False),
    "MS_REGION": lambda flipper: flipper.input.region,
    "CUR_DEFINE": Flipper.cursor_define, "MS_CURSOR": Flipper.mouse_cursor, "MS_CURON": Flipper.cursor_on,
    "MS_CUROFF": Flipper.cursor_off, "MS_SETXY": Flipper.mouse_move, "MS_WINDOW": Flipper.mouse_window,
    "MS_CURR_X": lambda flipper: flipper.screen.pointer.x, "MS_CURR_Y": lambda flipper: flipper.screen.pointer.y,
    "MS_BUTTON": lambda flipper: flipper.screen.pointer.buttons,
    "MS_MASK": Flipper.mouse_mask,
    "MS_MICKEY": lambda flipper: flipper.input.mickey(),
    "MS_MSTATE": lambda flipper, flag: flipper.input.flag(flipper.input.mouse_flags, flag),
    "MS_REPEAT": lambda flipper, *args: flipper.input.repeat(*args),
    "KEY_PRESS": Flipper.key_press, "KP_ASCII": lambda flipper: flipper.last_ascii,
    "KP_SCAN": lambda flipper: flipper.last_scan, "KP_BUTTON": Flipper.key_button,
    "KP_ABS_X": lambda flipper: flipper.last_pointer.x if flipper.last_pointer else 0,
    "KP_ABS_Y": lambda flipper: flipper.last_pointer.y if flipper.last_pointer else 0,
    "KP_SCALE_X": Flipper.key_scale,
    "KP_SCALE_Y": lambda flipper: flipper.key_scale(vertical=True),
    "KP_TIME": lambda flipper: flipper.input.tick,
    "KP_FLAGS": lambda flipper, flag: flipper.input.flag(flipper.input.key_flags, flag),
    "KP_MSTATE": lambda flipper, flag: flipper.input.flag(flipper.last_mouse_flags, flag),
    "RET_TIME": lambda flipper: bios_time(),
    "TIME_SET": lambda flipper, *args: flipper.input.time_set(*args),
    "TIME_STOP": lambda flipper: flipper.input.time_stop(),
    "TIME_START": lambda flipper: flipper.input.time_start(),
    "MENU_OPEN": lambda flipper, *args: flipper.menus.open(*args),
    "MENU_EDIT": lambda flipper, *args: flipper.menus.edit(*args),
    "MENU_ITEM": lambda flipper, *args: flipper.menus.item(*args),
    "MENU_COLOR": lambda flipper, *args: flipper.menus.set_colors(*args),
    "MENU_WAKE": lambda flipper, handle: flipper.menus.wake(handle),
    "MENU_SLEEP": lambda flipper, handle: flipper.menus.sleep(handle),
    "MENU_ONLY": lambda flipper, handle: flipper.menus.only(handle),
    "IS_MENU_ON": lambda flipper, handle: flipper.menus.active(handle),
    "BUTTON_ADD": lambda flipper, *args: flipper.menus.button(*args),
    "BUTTON_EDT": lambda flipper, *args: flipper.menus.button_edit(*args),
    "BUTTON_CNT": lambda flipper, handle=None: flipper.menus.count(handle),
    "BUTTON_CUR": lambda flipper, handle=None: flipper.menus.current(handle),
    "BUTTON_HOT": lambda flipper, *args: flipper.menus.hot(*args),
    "CLR_BUTTON": lambda flipper, *args: flipper.menus.clear_button(*args),
    "CLR_MENU": lambda flipper, handle: flipper.menus.clear(handle),
    "CLR_ALL": lambda flipper: flipper.menus.clear_all(),
    "SCROLL_BAR": lambda flipper, *args: flipper.menus.scrollbar(*args),
    "SCROLL_HOT": lambda flipper, orientation: flipper.menus.scroll_hit(orientation),
    "KP_MENU": lambda flipper: flipper.menus.last_menu,
    "KP_ITEM_NO": lambda flipper: flipper.menus.last_item,
}
