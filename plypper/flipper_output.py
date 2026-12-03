"""Flipper's file-based PostScript, HP-GL and raster printer devices."""

from dataclasses import dataclass
from decimal import Decimal
import os
from types import SimpleNamespace
from struct import unpack_from

from .flipper_image import Raster, postscript_document, postscript_image
from .storage import FilePaths, atomic_write
from .forms import Form


@dataclass(frozen=True)
class PrinterRecord:
    number: int
    name: str
    dpi_x: int
    dpi_y: int


def printer_catalog():
    """PRX_TBL.BIN consists of 44-byte descriptors followed by command tables."""
    try:
        table = FilePaths.native("PRX_TBL.BIN").read_bytes()
    except OSError:
        return []
    printers = []
    pos = 0
    while pos < len(table):
        if pos + 44 > len(table):
            return []
        name = table[pos:pos + 25].decode("cp437")
        identifier, size = unpack_from("<HH", table, pos + 26)
        dpi_x, dpi_y = unpack_from("<HH", table, pos + 40)
        pos += 44 + size
        if pos > len(table) or not identifier or not dpi_x or not dpi_y:
            return []
        printers.append(PrinterRecord(identifier, name, dpi_x, dpi_y))
    return printers


class PrintSurface:
    """Render into the spool while the user's screen stays visible."""
    def __init__(self, terminal, screen):
        self.terminal = terminal
        self.graphics = screen
        self.dirty = False

    def render_graphics(self):
        self.dirty = True

    def __getattr__(self, name):
        return getattr(self.terminal, name)


SHADES = (
    (255,) * 8, (255, 85) * 4, (255, 17) * 4, (255, 0) * 4,
    (119, 238) * 4, (129, 66, 36, 255, 24, 36, 66, 129), (17, 17, 17, 255) * 2,
    (136, 68, 34, 17) * 2, (17, 34, 68, 136) * 2, (240, 15) * 4,
    (17,) * 8, (153, 68) * 4, (17, 68) * 4, (17, 0, 68, 0) * 2,
    (16, 1) * 4, (0,) * 8,
)
PAPER_COLORS = ("#000000", "#0000aa", "#00aa00", "#00aaaa", "#aa0000", "#aa00aa", "#aaaa00", "#ffffff")
SCREEN_STATE = ("terminal", "screen", "max_x", "max_y", "active_bios", "views", "view_handle",
                "active_point", "pages", "picture_stack")


class PrintOutput:
    def __init__(self, flipper, line_patterns):
        self.flipper = flipper
        self.line_patterns = line_patterns
        self.kind = None
        self.route = 0
        self.saved = None
        self.hp_type = 0
        self.rotations = {"PS": 0, "HP": 0}
        self.widths = {"PS": [0] * 16, "HP": [0] * 16, "LEGACY": [-1] * 16}
        self.hp_patterns = {}
        self.velocity = None
        self.units = [640, 480, 232, 232, 10160, 7700, 0, 0]
        self.driver = PrinterRecord(0, "", 0, 0)
        self.raster_path = None
        self.escape = 0
        self.open_raster_pages = set()
        self.options = [1, 0, 0, 0, 0]
        self.aspect = [3, 4]
        self.explicit_aspect = False
        self.monochrome = False
        self.ink = [0] + [1] * 15
        self.shades = list(SHADES)
        self.colors = None
        self.rgb = {}
        self.commands = []
        self.pages = []
        self.checkpoint = b""

    def list_printers(self, values=None):
        printers = printer_catalog()
        if not printers:
            return None
        if isinstance(values, list):
            labels = [f"{p.number:3}. {p.name}" for p in printers[:len(values)]]
            values[:len(labels)] = labels
        return len(printers)

    def load(self, identifier, destination):
        driver = next((p for p in printer_catalog() if p.number == identifier), None)
        if driver is None or not isinstance(destination, str) or not destination.strip():
            self.flipper.print_status = 1
            return self.flipper.failure(30, 74, 0)
        target = self._target(destination, ".ps")
        try:
            with target.open("ab"):
                pass
        except OSError:
            self.flipper.print_status = 2
            return self.flipper.failure(16, 74, 0)
        self.driver = driver
        self.raster_path = target
        self.monochrome = True
        self.flipper.print_status = 0
        return driver.number

    def view_height(self):
        f = self.flipper
        if self.kind == "MEMORY" and f.view_handle == 0:
            return self.band_height
        return f.view.height

    def ready(self, port=0):
        if port not in (0, 1, 2):
            return 0
        path = self.raster_path or self.flipper.printer.path
        if path.exists():
            return int(path.is_file() and os.access(path, os.W_OK))
        return int(path.parent.is_dir() and os.access(path.parent, os.W_OK))

    def set_escape(self, value=None):
        if value is not None:
            self.escape = int(bool(value))
        return self.escape

    def image_aspect(self, image):
        ratio = image.width / image.height
        if self.explicit_aspect:
            view = self.flipper.screen
            ratio *= (self.aspect[1] / self.aspect[0]) / (view.width / view.height)
        return ratio

    def header(self, target):
        if isinstance(target, list):
            fields = [self.driver.number, self.driver.name, self.driver.dpi_x, self.driver.dpi_y,
                      0, -1, 0, 0, 0, self.flipper.print_units, *self.aspect, *self.options]
            target[:min(len(target), 17)] = fields[:len(target)]

    def set_aspect(self, x, y):
        if not (1 <= x <= 1000 and 1 <= y <= 1000):
            return self.flipper.failure(6, 76)
        self.aspect = [int(x), int(y)]
        self.explicit_aspect = True

    def set_options(self, *values):
        for i, value in enumerate(values[:5]):
            if value is not None:
                self.options[i] = int(bool(value))
        self.monochrome = True

    def set_ink(self, values):
        if isinstance(values, list) and len(values) >= 16:
            self.ink = [old if value is None else int(bool(value)) for old, value in zip(self.ink, values)]
            self.monochrome = True

    def set_colors(self, values=None, value=None):
        if isinstance(values, list):
            if len(values) >= 16 and all(isinstance(n, (int, Decimal)) for n in values[:16]):
                self.colors = [int(n) & 63 for n in values[:16]]
            return 7
        if values is None:
            return 7
        if value is not None and 0 <= values < 16:
            if self.colors is None:
                self.colors = [7, 1, 2, 3, 4, 5, 6, 0] * 2
            self.colors[int(values)] = int(value) & 63
            return self.colors[int(values)]
        return 0

    def set_shade(self, color, values, *, references=None):
        if not isinstance(values, list) or not 0 <= color <= 63:
            return
        color = int(color)
        if len(values) == 3:
            default = ((90, 88, 85), (5, 6, 36), (30, 53, 16), (12, 39, 73),
                       (53, 8, 14), (65, 19, 43), (89, 85, 19), (4, 4, 6))
            if references and 0 in references:
                values[:] = self.rgb.get(color, default[color % 8])
            elif all(value is not None for value in values):
                self.rgb[color] = tuple(min(100, max(0, int(n))) for n in values)
        elif len(values) >= 8 and color < 16:
            if references and 0 in references:
                values[:8] = self.shades[color]
            elif all(value is not None for value in values[:8]):
                self.shades[color] = tuple(int(value) & 255 for value in values[:8])

    def prepare_raster(self, image):
        palette = self.flipper.screen.palette
        pixels = image.pixels
        if self.colors is not None:
            palette = [("#" + "".join(f"{round(n * 255 / 100):02x}" for n in self.rgb[c]))
                       if c in self.rgb else PAPER_COLORS[c % 8] for c in self.colors]
        elif self.monochrome:
            _, shading, inverse, _, _ = self.options
            if shading:
                pixels = bytes(int(bool(self.shades[p][y % 8] & (128 >> (x % 8)))) ^ inverse
                               for y in range(image.height)
                               for x, p in enumerate(image.pixels[y * image.width:(y + 1) * image.width]))
                palette = ["#000000", "#ffffff"]
            else:
                palette = ["#000000" if on else "#ffffff" for on in self.ink]
        if self.options[0]:
            return Raster(image.width, image.height, pixels), palette
        rotated = bytes(pixels[y * image.width + x]
                        for x in range(image.width) for y in reversed(range(image.height)))
        return Raster(image.height, image.width, rotated), palette

    def append_raster(self, target, image, palette, page_width, page_height, width, height, left, top):
        page = postscript_image(image, palette, page_width, page_height, width, height, left, top)
        pages = list(self.flipper.print_pages.get(target, ()))
        if pages and target in self.open_raster_pages:
            # setpagedevice may clear the paper. Keep one page setup, with all
            # positioned captures followed by a single form feed.
            old = pages.pop()
            previous_header, _, previous_image = old.partition(b"\n")
            _, _, next_image = page.partition(b"\n")
            page = previous_header + b"\n" + previous_image.removesuffix(b"showpage\n") + next_image
        pages.append(page)
        atomic_write(target, postscript_document(pages))
        self.flipper.print_pages[target] = pages
        if self.monochrome and not self.options[3]:
            self.open_raster_pages.add(target)
        else:
            self.open_raster_pages.discard(target)

    def _target(self, destination, suffix):
        name = str(destination).strip()
        if name.upper().rstrip(":") in {"PRN", "PLOTTER", "LPT1", "LPT2", "LPT3", "LJIII", "COM1", "COM2"}:
            return self.flipper.printer.default.with_suffix(suffix)
        return FilePaths.native(name)

    def width(self, kind, color, value=None):
        if not 0 <= color < 16:
            return 0
        if value is not None:
            self.widths[kind][int(color)] = max(0, int(value))
        return self.widths[kind][int(color)]

    def rotate(self, kind, value=None):
        if value in (0, 90):
            self.rotations[kind] = int(value)
            if kind == "HP":
                self._hp_units()
        return self.rotations[kind]

    def _hp_units(self):
        portrait = bool(self.hp_type) != bool(self.rotations["HP"])
        self.units[:6] = [640, 480, 232, 4484, 7800, 10160] if portrait else [640, 480, 232, 232, 10160, 7700]

    def hp_setup(self, profile=0):
        self.hp_type = int(bool(profile))
        self.rotations["HP"] = 0
        self.widths["HP"] = [0] * 16
        self.hp_patterns.clear()
        self._hp_units()

    def ps_setup(self):
        self.units[:2] = self.ps_dimensions()
        self.widths["PS"] = [0] * 16

    def ps_dimensions(self):
        return (714, 536) if self.rotations["PS"] else (540, 405)

    def hp_units(self, target):
        if not isinstance(target, list) or len(target) < 8:
            return
        updates = list(self.units)
        for i, value in enumerate(target[:8]):
            if isinstance(value, (int, float, Decimal)):
                updates[i] = int(value)
        if 0 < updates[0] <= 32767 and 0 < updates[1] <= 32767:
            self.units = updates
        target[:8] = self.units

    def hp_pattern(self, index, number, length=None):
        index = int(index)
        old = self.hp_patterns.get(index, (index, 1))
        self.hp_patterns[index] = (int(number), old[1] if length is None else float(length))

    def hp_send(self, command):
        if self.kind == "HP":
            self._flush_pixels()
            self.commands.append(command)

    def lj_eject(self):
        if self.kind == "HP":
            self.hp_send("\x1b%1A\x0c\r\x1b%0B")

    def hp_velocity(self, value):
        self.velocity = max(0, float(value))
        if self.kind == "HP":
            self.commands.append(f"VS{self.velocity:g};")
        return 0

    def _surface(self, width, height, bios):
        f = self.flipper
        self.saved = {key: getattr(f, key) for key in SCREEN_STATE}
        self.saved_bounds = f.plot.bounds
        screen = type(f.screen)(width, height)
        screen.palette = list(f.screen.palette)
        view = type(f.view)(0, 0, width, height, world_x=f.view.world_x, world_y=f.view.world_y)
        f.terminal = PrintSurface(f.terminal, screen)
        f.screen = screen
        f.max_x, f.max_y = width - 1, height - 1
        f.views, f.view_handle = {0: view}, 0
        f.active_bios, f.active_point = bios, (0, 0)
        f.pages, f.picture_stack, f.plot.bounds = {0: screen.pixels}, [], None
        self.checkpoint = bytes(screen.pixels)

    def _restore(self):
        if self.saved is not None:
            for key, value in self.saved.items():
                setattr(self.flipper, key, value)
            self.flipper.plot.bounds = self.saved_bounds
        self.saved = None
        self.checkpoint = b""
        self.kind = None
        self.route = 0

    def fullscreen(self):
        if self.kind not in ("PS", "HP"):
            return False
        if self.saved is None:
            w, h = self.ps_dimensions() if self.kind == "PS" else self.units[:2]
            if w * h > 16_777_216:
                raise ValueError("Vector surface exceeds 16 megapixels")
            self._surface(w, h, 1000)
        return True

    def file_target(self, kind, rotation):
        terminal, printer = self.flipper.terminal, self.flipper.printer
        if printer.path != printer.default:
            return printer.path
        name = f"{kind}_TEST.{rotation}"
        if terminal.display or terminal.injected_keys or hasattr(terminal, "read_key"):
            form = Form(terminal, None, None)
            label = "Enter File Name: "
            cell = SimpleNamespace(value=name.ljust(min(64, terminal.column_count - len(label))))
            terminal.write(0, 0, label)
            fields = []
            form.add(fields, 0, len(label), cell, "@K " + "X" * len(cell.value), None)
            form.read(fields)
            name = cell.value.strip() or name
        return FilePaths.native(name)

    def open(self, kind, device="FILE"):
        name = str(device or "SCREEN").strip()
        if self.kind is not None:
            self.close()
        if name.upper() in ("", "SCREEN"):
            return
        rotation = self.rotations[kind]
        suffix = ".ps" if kind == "PS" else ".hpgl"
        if name.upper() in ("FILE", "LJIII_FILE"):
            target = self.file_target(kind, rotation)
        else:
            target = self._target(name, suffix)
        self.laserjet = kind == "HP" and name.upper() in ("LJIII", "LJIII_FILE")
        if kind == "HP":
            self.hp_setup(int(self.laserjet))
        else:
            self.ps_setup()
        empty = postscript_document([]) if kind == "PS" else f"IN;RO{self.rotations['HP']};\r\nIW;IP;".encode("ascii")
        atomic_write(target, empty)
        self.pages, self.commands = [], []
        self.target, self.kind = target, kind
        self.open_velocity = self.velocity
        self.route = 1 if name.upper().rstrip(":") in {"LPT1", "LPT2", "LPT3", "PLOTTER", "LJIII"} else 2

    def _vector_point(self, x, y):
        if self.kind == "PS":
            return (36 + x, (572 if self.rotations["PS"] else 750) - y)
        width, height, left, bottom, right, top, dx, dy = self.units
        return (round(left + x * (right - left) / max(1, width - 1)) + dx,
                round(top - y * (top - bottom) / max(1, height - 1)) + dy)

    def _pen(self, color, pattern, erase=False):
        width = self.widths[self.kind][color]
        if self.kind == "PS":
            runs = []
            for bit in range(16):
                mark = bool(self.line_patterns[pattern] & (32768 >> bit))
                if bit == 0 or mark != previous:
                    runs.append(1)
                else:
                    runs[-1] += 1
                previous = mark
            dash = " ".join(map(str, runs)) if pattern else ""
            self.commands.extend([f"{int(erase)} setgray {width / 10 if width else 1:g} setlinewidth",
                                  f"[{dash}] 0 setdash"])
        else:
            pen = color % 6 or 6
            number, length = self.hp_patterns.get(pattern, (pattern, 1))
            self.commands.extend([f"SP{pen};", f"LT{number},{length:g};" if pattern else "LT;"])
            if self.laserjet and width:
                self.commands.append(f"PW{width / 100:g};")

    def _stroke(self, x1, y1, x2, y2, color, pattern=0, *, erase=False):
        x1, y1 = self._vector_point(x1, y1)
        x2, y2 = self._vector_point(x2, y2)
        self._pen(color, pattern, erase)
        if self.kind == "PS":
            self.commands.extend([f"{x1} {y1} moveto", f"{x2} {y2} lineto", "stroke"])
        else:
            self.commands.extend([f"PA{x1},{y1};", "PD;", f"PA{x2},{y2};", "PU;"])

    def begin_shape(self, vertices, color, *, closed):
        if self.kind not in ("HP", "PS") or self.saved is None:
            return False
        f = self.flipper
        if (f.xor or f.fill_pattern not in (0, 1) or f.fill_pattern in f.patterns
                or not all(f._inside(x, y) for x, y in vertices)):
            return False
        self._flush_pixels()
        pattern = self.line_patterns.index(f.line_pattern) if f.line_pattern in self.line_patterns else 0
        self._pen(color, pattern)
        points = [self._vector_point(x + f.view.x, y + f.view.y) for x, y in vertices]
        fill = closed and f.fill_pattern
        x, y = points[0]
        if self.kind == "PS":
            self.commands.append(f"newpath {x} {y} moveto")
            self.commands.extend(f"{px} {py} lineto" for px, py in points[1:])
            if closed:
                self.commands.append("closepath")
            if fill:
                self.commands.append("gsave fill grestore")
            self.commands.append("stroke")
        else:
            self.commands.extend(["PU;", f"PA{x},{y};"])
            if fill:
                self.commands.append("PM0;")
            self.commands.append("PD;")
            self.commands.extend(f"PA{px},{py};" for px, py in points[1:])
            if closed:
                self.commands.append(f"PA{x},{y};")
            self.commands.append("PU;")
            if fill:
                self.commands.extend(["PM2;", "FP;", "EP;"])
        return True

    def _flush_pixels(self):
        if self.saved is None or not self.flipper.terminal.dirty:
            return
        screen = self.flipper.screen
        old, new = self.checkpoint, bytes(screen.pixels)
        for y in range(screen.height):
            start = y * screen.width
            stop = start + screen.width
            if old[start:stop] == new[start:stop]:
                continue
            x = start
            while x < stop:
                if new[x] == old[x]:
                    x += 1
                    continue
                end = x + 1
                while end < stop and new[end] == new[x] and old[end] != new[end]:
                    end += 1
                self._stroke(x - start, y, end - 1 - start, y, new[x], erase=new[x] == 0)
                x = end
        self.checkpoint = new
        self.flipper.terminal.dirty = False

    def begin_line(self, x1, y1, x2, y2, color):
        if self.kind not in ("HP", "PS") or self.saved is None:
            return False
        f = self.flipper
        if f.xor or not (f._inside(x1, y1) and f._inside(x2, y2)):
            return False
        self._flush_pixels()
        pattern = self.line_patterns.index(f.line_pattern) if f.line_pattern in self.line_patterns else 0
        view = f.view
        self._stroke(int(x1) + view.x, int(y1) + view.y, int(x2) + view.x, int(y2) + view.y, color, pattern)
        return True

    def end_vector(self):
        self.checkpoint = bytes(self.flipper.screen.pixels)
        self.flipper.terminal.dirty = False

    def _page(self):
        self._flush_pixels()
        commands = ["<< /PageSize [612 792] >> setpagedevice", "gsave", "1 setlinecap"]
        if self.rotations["PS"]:
            commands.extend(["612 0 translate", "90 rotate"])
        commands.extend([*self.commands, "grestore", "showpage", ""])
        return "\n".join(commands).encode("ascii")

    def eject(self):
        if self.kind != "PS":
            return
        pages = [*self.pages, self._page()]
        atomic_write(self.target, postscript_document(pages))
        self.flipper.print_pages.pop(self.target.resolve(), None)
        self.open_raster_pages.discard(self.target.resolve())
        self.pages = pages
        self.commands = []
        if self.saved is not None:
            self.flipper.screen.pixels[:] = bytes(len(self.checkpoint))
            self.end_vector()

    def close(self):
        if self.kind == "MEMORY":
            self.memory_close()
            return
        if self.kind == "PS":
            self._flush_pixels()
            if self.commands or not self.pages:
                self.eject()
        elif self.kind == "HP":
            self._flush_pixels()
            header = [f"IN;RO{self.rotations['HP']};", "IW;IP;"]
            if self.open_velocity is not None:
                header.append(f"VS{self.open_velocity:g};")
            body = "\r\n".join([*header, *self.commands, "SP0;"]).encode("cp437")
            if self.laserjet:
                body = b"\x1b%0B" + body + b"\x1b%1A"
            atomic_write(self.target, body)
        self._restore()

    def memory_open(self, x, y, *parameters):
        if self.kind is not None or x <= 0 or y <= 0:
            return 0
        if parameters:
            width, height = int(x), int(y)
            head_rows = max(1, int(parameters[0]))
            physical_size = (width * 100 / (self.driver.dpi_x or 72), height * 100 / (self.driver.dpi_y or 72))
        else:
            width = max(8, int(x) * (self.driver.dpi_x or 72) // 100)
            height = max(1, int(y) * (self.driver.dpi_y or 72) // 100)
            head_rows = 24
            physical_size = float(x), float(y)
        width = max(8, width // 8 * 8)
        if height < 1 or width * height > 16_777_216:
            return 0
        # The DOS driver assigns complete printhead passes from a 250 KiB
        # workspace. Coordinates continue to address the entire logical page.
        self.band_height = max(head_rows, 256_000 // width // head_rows * head_rows)
        self.swath_count = (height + self.band_height - 1) // self.band_height
        self._surface(width, height, 1000)
        self.flipper.max_y = self.band_height - 1
        self.memory_size = physical_size
        self.bands = {}
        self.kind = "MEMORY"
        self.swath = 1
        return self.swath_count

    def memory_swath(self, index):
        if self.kind == "MEMORY" and 1 <= index <= self.swath_count:
            if self.swath != int(index):
                pixels = self.flipper.screen.pixels
                pixels[:] = bytes(len(pixels))
            self.swath = int(index)

    def memory_print(self, width=100, height=100, left=0, top=0):
        if self.kind != "MEMORY":
            return
        f = self.flipper
        if isinstance(width, str):
            if not self.load(height, width):
                return
            width, height, left, top = 100, 100, 0, 0
        screen = f.screen
        band_size = screen.width * self.band_height
        start = (self.swath - 1) * band_size
        self.bands[self.swath] = bytes(screen.pixels[start:start + band_size])
        if len(self.bands) != self.swath_count:
            return
        assembled = bytearray().join(self.bands[i] for i in range(1, self.swath_count + 1))
        previous_units, previous_pixels = f.print_units, screen.pixels
        try:
            f.print_units = 2
            screen.pixels = assembled
            f.printer_area(0, 0, screen.width - 1, screen.height - 1,
                           self.memory_size[0] * float(width) / 100, self.memory_size[1] * float(height) / 100,
                           left, top)
            if f.print_status == 0:
                self.bands.clear()
        finally:
            f.print_units, screen.pixels = previous_units, previous_pixels

    def memory_close(self):
        if self.kind == "MEMORY":
            self.bands.clear()
            self._restore()


def device(method, *prefix):
    def call(flipper, *args, **kwargs):
        return getattr(flipper.output, method)(*prefix, *args, **kwargs)
    return call


OUTPUT_FUNCTIONS = {
    "PS_OPEN": device("open", "PS"), "PS_SETUP": device("ps_setup"), "PS_CLOSE": device("close"),
    "PS_ROTATE": device("rotate", "PS"), "PS_LNWIDTH": device("width", "PS"), "PS_EJECT": device("eject"),
    "HP_OPEN": device("open", "HP"), "HP_SETUP": device("hp_setup"), "HP_CLOSE": device("close"),
    "HP_ROTATE": device("rotate", "HP"), "HP_LNWIDTH": device("width", "HP"),
    "HP_UNITS": device("hp_units"), "HP_LTPAT": device("hp_pattern"), "HP_VS": device("hp_velocity"),
    "LINE_WIDTH": device("width", "LEGACY"),
    "RET_HP": lambda f: f.output.route, "HPGL_SEND": device("hp_send"), "LJ3_EJECT": device("lj_eject"),
    "PRT_CHECK": device("ready"), "PRT_ESCAPE": device("set_escape"),
    "PRT_LIST": device("list_printers"), "PRT_LOAD": device("load"), "PRT_HEADER": device("header"),
    "PRT_ASPECT": device("set_aspect"), "PRT_OPTS": device("set_options"), "PRT_COLORS": device("set_ink"),
    "COLR_TABLE": device("set_colors"), "SHAD_TABLE": device("set_shade"),
    "MPRT_OPEN": device("memory_open"), "MPRT_SWATH": device("memory_swath"),
    "MPRT_SCRN": device("memory_print"), "MPRT_CLOSE": device("memory_close"),
}
