"""The Flipper graphics and input profile for Plypper's text panel."""

from dataclasses import dataclass, field
from math import ceil, cos, floor, radians, sin
from operator import and_, or_, xor
from pathlib import Path

from .flipper_image import Raster, pcx_header, pcx_image, postscript_document, postscript_image
from .flipper_plot import Plot
from .printer import Printer
from .storage import FilePaths, atomic_write, data_path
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


@dataclass
class Viewport:
    x: int
    y: int
    width: int
    height: int
    background: int = 0
    world_x: tuple = (100, 0, 1)
    world_y: tuple = (100, 0, 1)
    backing: bytes | None = None
    hidden: bytes | None = None


@dataclass
class GraphicsScreen:
    width: int = WIDTH
    height: int = HEIGHT
    color_mask: int = 15
    palette: list[str] = field(default_factory=lambda: list(VGA_PALETTE))
    pixels: bytearray = field(init=False)
    mouse_enabled: bool = False
    show_text: bool = False
    cursor_visible: bool = False
    pointer: GraphicsPointer = field(init=False)
    cursor_mask: tuple[int, int, tuple[int, ...], tuple[int, ...]] | None = None

    def __post_init__(self):
        self.pixels = bytearray(self.width * self.height)
        self.pointer = GraphicsPointer(self.width // 2, self.height // 2, 0)
        if self.color_mask == 1:
            self.palette[1] = self.palette[15]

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
                        image[offset] = (image[offset] if keep & mask else 0) ^ (self.color_mask if invert & mask else 0)
        return image


class Flipper:
    def __init__(self, terminal, printer=None):
        self.terminal = terminal
        self.printer = printer if printer is not None else Printer(Path("flipper"))
        self.screen = GraphicsScreen()
        self.initialized = False
        self.mode = 4
        self.active_bios = 3
        self.max_x = self.max_y = 0
        self.last_ascii = 0
        self.last_scan = 0
        self.last_pointer = None
        self.mouse_bounds = None
        self.patterns = {}
        self.fill_pattern = 0
        self.line_pattern = LINE_PATTERNS[0]
        self.xor = 0
        self.aspect = 1
        self.colors = list(range(16))
        self.view_handle = 0
        self.views = {0: Viewport(0, 0, WIDTH, HEIGHT)}
        self.picture = None
        self.plot = Plot(self)
        self.print_units = 2
        self.print_status = 0
        self.print_progress = 0
        self.print_pages = {}

    @property
    def view(self):
        return self.views[self.view_handle]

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

    def graph_mode(self, mode):
        if mode not in GRAPH_MODES:
            return -1
        self.mode = mode
        return GRAPH_MODES[mode][0]

    def fullscreen(self):
        if self.terminal.graphics is self.screen:
            return
        if not self.initialized:
            raise ValueError("FSCREEN requires FLIP_INIT")
        bios, width, height, mask = GRAPH_MODES[self.mode]
        screen = GraphicsScreen(width, height, mask, mouse_enabled=self.screen.mouse_enabled,
                                cursor_visible=self.screen.cursor_visible, cursor_mask=self.screen.cursor_mask)
        if (width, height) == (self.screen.width, self.screen.height):
            screen.pointer = self.screen.pointer
        self.terminal.set_graphics(screen)
        self.screen = screen
        self.active_bios = bios
        self.max_x, self.max_y = width - 1, height - 1
        self.views = {0: Viewport(0, 0, width, height)}
        self.view_handle = 0
        self.plot.bounds = None
        self.mouse_bounds = None

    def text_mode(self):
        self.terminal.set_graphics(None)
        self.active_bios = 3

    def bios_mode(self):
        if self.terminal.graphics is self.screen:
            return self.active_bios
        return BIOS_MODE if self.terminal.graphics is not None else 3

    def color(self, value):
        value = int(value) & 15
        return int(bool(value)) if self.screen.color_mask == 1 else value

    def set_palette(self, index, red, green, blue):
        index = int(index)
        components = [int(value) for value in (red, green, blue)]
        if not 0 <= index < 16 or any(not 0 <= channel <= 63 for channel in components):
            raise ValueError("SET_VGAPAL requires a palette index 0–15 and RGB components 0–63")
        self.screen.palette[index] = "#" + "".join(f"{(channel * 255 + 31) // 63:02x}" for channel in components)
        self.terminal.render_graphics()

    def _inside(self, x, y):
        return 0 <= x < self.view.width and 0 <= y < self.view.height

    def _offset(self, x, y):
        return (y + self.view.y) * self.screen.width + x + self.view.x

    def _draw(self, x, y, color):
        if self._inside(x, y):
            offset = self._offset(x, y)
            self.screen.pixels[offset] = self.screen.pixels[offset] ^ color if self.xor else color

    def pixel(self, x, y, color):
        if self.terminal.graphics is self.screen:
            self._draw(int(x), int(y), self.color(color))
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
            view.backing = self._view_image(view)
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

    def view_close(self, handle, erase):
        if not handle or handle not in self.views:
            return
        view = self.views.pop(handle)
        if erase and view.hidden is None:
            self._view_erase(view)
            self.terminal.render_graphics()
        if handle == self.view_handle:
            self.view_handle = 0

    def view_swap(self, handle, hide=0):
        if handle not in self.views:
            return 0
        previous = self.view_handle
        if handle != previous:
            view = self.view
            if hide and previous:
                view.hidden = self._view_image(view)
                self._view_erase(view)
            self.view_handle = int(handle)
            view = self.view
            if view.hidden is not None:
                if view.backing is not None:
                    view.backing = self._view_image(view)
                self._view_restore(view, view.hidden)
                view.hidden = None
            self.terminal.render_graphics()
        return previous

    def in_view(self, handle, x, y):
        view = self.views.get(handle)
        return int(view is not None and view.x <= x < view.x + view.width
                   and view.y <= y < view.y + view.height)

    def set_world(self, xscale, yscale, xorigin, yorigin, xdir, ydir):
        if xscale and yscale:
            self.view.world_x = (xscale, xorigin, xdir)
            self.view.world_y = (yscale, yorigin, ydir)

    @staticmethod
    def _coord(value, system, dimension, start, world):
        if system == 0:
            scale, origin, direction = world
            if direction < 0:
                return int(origin) - floor(value * (dimension - 1) / scale + 0.5)
            return floor((value - origin) * (dimension - 1) / scale + 0.5)
        if system == 2:
            return start + floor(value * (dimension - 1) / 100 + 0.5)
        return 0

    def at_x(self, value, system):
        if system == 1:
            return self.plot.coordinate(value)
        return self._coord(value, system, self.view.width, self.view.x, self.view.world_x)

    def at_y(self, value, system):
        if system == 1:
            return self.plot.coordinate(value, vertical=True)
        return self._coord(value, system, self.view.height, self.view.y, self.view.world_y)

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

    def line(self, x1, y1, x2, y2, color):
        if self.terminal.graphics is self.screen:
            color = self.color(color)
            for x, y in self._line_points(int(x1), int(y1), int(x2), int(y2), self.line_pattern):
                self._draw(x, y, color)
            self.terminal.render_graphics()

    def polyline(self, x, y, points, color):
        if self.terminal.graphics is not self.screen:
            return
        if len(points) < 4 or len(points) % 2:
            raise ValueError("FPOLY_LINE requires an even array of at least four coordinates")
        x, y, color = int(x), int(y), self.color(color)
        vertices = [(x + int(dx), y + int(dy)) for dx, dy in zip(points[::2], points[1::2])]
        if self.fill_pattern and vertices[-1] != vertices[0]:
            vertices.append(vertices[0])
        edges = list(zip(vertices, vertices[1:]))
        if self.fill_pattern:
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

    def pie_aspect(self, ratio=None):
        if ratio is not None:
            self.aspect = ratio
        return self.aspect

    def polar_line(self, x, y, radius, angle, color):
        angle = radians(angle % 3600 / 10)
        x, y = int(x), int(y)
        radius = float(radius)
        self.line(x, y, x + round(radius * cos(angle)),
                  y - round(radius * float(self.aspect) * sin(angle)), color)

    def oval(self, x, y, x_radius, y_radius, color):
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

    def circle(self, x, y, radius, color):
        self.oval(x, y, radius, radius, color)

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

    def box(self, x1, y1, x2, y2, color):
        if self.terminal.graphics is not self.screen:
            return
        left, right = sorted((int(x1), int(x2)))
        top, bottom = sorted((int(y1), int(y2)))
        color = self.color(color)
        pattern = self._fill_colors(self.fill_pattern, color)
        for y in range(max(0, top), min(self.view.height - 1, bottom) + 1):
            for x in range(max(0, left), min(self.view.width - 1, right) + 1):
                if x in (left, right) or y in (top, bottom):
                    self._draw(x, y, color)
                elif self.fill_pattern:
                    self._fill_pixel(x, y, pattern)
        self.terminal.render_graphics()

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
        image = self._capture(x1, y1, x2, y2)
        if image is None or min(width, height, left, top) < 0:
            self.print_status = 2
            return 0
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
            width = height * image.width / image.height
        elif not height:
            height = width * image.height / image.width
        page_width, page_height = max(595, ceil(left + width)), max(842, ceil(top + height))
        target = self.printer.path
        if target == self.printer.default:
            target = target.with_suffix(".ps")
        target = target.resolve()
        pages = [*self.print_pages.get(target, ()),
                 postscript_image(image, self.screen.palette, page_width, page_height, width, height, left, top)]
        try:
            atomic_write(target, postscript_document(pages))
        except OSError:
            self.print_status = 3
            return 0
        self.print_status = 0
        self.print_progress = 100
        self.print_pages[target] = pages
        return 1

    def printer_screen(self, width, height, left, top):
        self.printer_area(0, 0, self.view.width - 1, self.view.height - 1, width, height, left, top)

    def mouse_reset(self):
        self.screen.mouse_enabled = True
        self.screen.cursor_visible = False
        self.screen.pointer = GraphicsPointer(self.screen.width // 2, self.screen.height // 2, 0)
        self.mouse_bounds = None
        return 3

    def mouse_halt(self):
        self.screen.mouse_enabled = self.screen.cursor_visible = False
        self.terminal.render_graphics()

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

    def cursor_off(self):
        self.screen.cursor_visible = False
        self.terminal.render_graphics()

    def mouse_move(self, x, y):
        if self.screen.mouse_enabled:
            self.screen.pointer = GraphicsPointer(
                min(max(int(x), 0), self.screen.width - 1),
                min(max(int(y), 0), self.screen.height - 1),
                self.screen.pointer.buttons,
            )
            self.terminal.render_graphics()

    def mouse_window(self, x1, y1, x2, y2):
        x1, x2 = sorted((int(x1), int(x2)))
        y1, y2 = sorted((int(y1), int(y2)))
        self.mouse_bounds = (max(0, min(self.max_x, x1)), max(0, min(self.max_y, y1)),
                             max(0, min(self.max_x, x2)), max(0, min(self.max_y, y2)))

    def key_button(self, buttons):
        return int(self.last_pointer is not None and buttons == self.last_pointer.buttons + 1)

    def key_press(self):
        for key, code in self.terminal.events():
            if isinstance(key, GraphicsPointer):
                if self.mouse_bounds is not None:
                    left, top, right, bottom = self.mouse_bounds
                    key = GraphicsPointer(min(max(key.x, left), right), min(max(key.y, top), bottom), key.buttons)
                self.screen.pointer = key
                self.last_pointer = key
                self.last_ascii = self.last_scan = 0
                return 4
            self.last_pointer = None
            control_letter = key.startswith("ctrl-") and len(key) == 6
            self.last_ascii = ASCII_KEYS.get(key, code if len(key) == 1 or control_letter else 0)
            scan_key = key.lower().translate(UNSHIFTED)
            if len(scan_key) > 1 and scan_key.startswith(("alt-", "ctrl-")):
                scan_key = scan_key.split("-", 1)[1]
            self.last_scan = SCAN_CODES.get(scan_key, 0)
            return 2
        raise ValueError("Input ended while Flipper was waiting for an event")


FLIPPER_FUNCTIONS = {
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
    "RET_XLOW": lambda flipper: flipper.plot.scale_value(0), "RET_XUP": lambda flipper: flipper.plot.scale_value(1),
    "RET_YLOW": lambda flipper: flipper.plot.scale_value(2), "RET_YUP": lambda flipper: flipper.plot.scale_value(3),
    "SET_TYPE": lambda flipper, *args: flipper.plot.type(*args),
    "SET_COLOR": lambda flipper, *args: flipper.plot.color(*args),
    "PLOT": lambda flipper, *args: flipper.plot.draw(*args),
    "FSCREEN": Flipper.fullscreen, "TEXTMODE": Flipper.text_mode, "RET_BIOS": Flipper.bios_mode,
    "GRMAX_X": lambda flipper: flipper.max_x, "GRMAX_Y": lambda flipper: flipper.max_y,
    "VIEW_OPEN": Flipper.view_open, "VIEW_SWAP": Flipper.view_swap, "VIEW_CLOSE": Flipper.view_close,
    "VIEW_CURR": lambda flipper: flipper.view_handle, "IN_VIEW": Flipper.in_view,
    "VIEW_WIDE": lambda flipper: flipper.view.width, "VIEW_HIGH": lambda flipper: flipper.view.height,
    "VIEW_XMIN": lambda flipper: flipper.view.x, "VIEW_YMIN": lambda flipper: flipper.view.y,
    "SET_WORLD": Flipper.set_world, "ATX": Flipper.at_x, "ATY": Flipper.at_y,
    "WLD_XSCALE": lambda flipper: flipper.view.world_x[0], "WLD_YSCALE": lambda flipper: flipper.view.world_y[0],
    "WLD_XORG": lambda flipper: flipper.view.world_x[1], "WLD_YORG": lambda flipper: flipper.view.world_y[1],
    "WLD_XDIR": lambda flipper: flipper.view.world_x[2], "WLD_YDIR": lambda flipper: flipper.view.world_y[2],
    "SET_VGAPAL": Flipper.set_palette, "SET_PAL": Flipper.palette_color,
    "FPSET": Flipper.pixel, "FPOINT": Flipper.point, "CLS_SCREEN": Flipper.clear,
    "SET_XOR": Flipper.xor_mode, "FLINE": Flipper.line, "PLINE": Flipper.polar_line,
    "FPOLY_LINE": Flipper.polyline, "FPOLYLINE": Flipper.polyline,
    "FCIRCLE": Flipper.circle, "FOVAL": Flipper.oval, "PIE_ASPECT": Flipper.pie_aspect,
    "FILLAREA": Flipper.fill_area, "PAINTAREA": Flipper.fill_area,
    "PIC_GET": Flipper.picture_get, "PIC_PUT": Flipper.picture_put, "PIC_FREE": Flipper.picture_free,
    "PCX_HEADER": Flipper.pcx_header, "FPCX_PUT": Flipper.pcx_put,
    "PRT_AREA": Flipper.printer_area, "PRT_SCREEN": Flipper.printer_screen,
    "PRT_SCALE": Flipper.printer_scale, "PRT_STAT": lambda flipper, reporting=None: flipper.print_status,
    "RET_PRTDN": lambda flipper: flipper.print_progress,
    "PAT_SETLIN": Flipper.select_line_pattern,
    "PAT_EDFILL": Flipper.edit_pattern, "PAT_SETFIL": Flipper.select_pattern, "FBOX": Flipper.box,
    "MS_RESET": Flipper.mouse_reset, "MS_HALT": Flipper.mouse_halt, "REGN_INIT": Flipper.mouse_regions,
    "CUR_DEFINE": Flipper.cursor_define, "MS_CURSOR": Flipper.mouse_cursor, "MS_CURON": Flipper.cursor_on,
    "MS_CUROFF": Flipper.cursor_off, "MS_SETXY": Flipper.mouse_move, "MS_WINDOW": Flipper.mouse_window,
    "MS_CURR_X": lambda flipper: flipper.screen.pointer.x, "MS_CURR_Y": lambda flipper: flipper.screen.pointer.y,
    "MS_BUTTON": lambda flipper: flipper.screen.pointer.buttons,
    "KEY_PRESS": Flipper.key_press, "KP_ASCII": lambda flipper: flipper.last_ascii,
    "KP_SCAN": lambda flipper: flipper.last_scan, "KP_BUTTON": Flipper.key_button,
    "KP_ABS_X": lambda flipper: flipper.last_pointer.x if flipper.last_pointer else 0,
    "KP_ABS_Y": lambda flipper: flipper.last_pointer.y if flipper.last_pointer else 0,
}
