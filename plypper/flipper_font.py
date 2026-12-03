"""Load Flipper bitmap and stroke fonts and paint them onto its graphics surface."""

from dataclasses import dataclass
from math import cos, radians, sin
import re
from struct import unpack_from
from types import SimpleNamespace

from .flipper_rom import FONT_8, FONT_16
from .forms import Get
from .numeric import NUMERIC_TYPES
from .storage import FilePaths
from .terminal import GraphicsPointer


@dataclass(frozen=True)
class Glyph:
    width: int
    rows: tuple[int, ...] = ()
    strokes: tuple[tuple[int, int, bool], ...] = ()


@dataclass(frozen=True)
class Font:
    height: int
    baseline: int
    cell_width: int
    glyphs: dict[int, Glyph]
    stroke: bool = False


@dataclass
class FontStyle:
    font: Font
    foreground: int = 7
    background: int = -1
    spacing: int = 0
    rotation: int = 0
    alignment: int = 2
    magnify_x: int = 1
    magnify_y: int = 1
    underline: tuple[int, int, int] = (0, 1, 7)

    def x_units(self, value):
        return round(value * self.magnify_x * 3 / 400) if self.font.stroke else value * self.magnify_x

    def y_units(self, value):
        return round(value * self.magnify_y / 200) if self.font.stroke else value * self.magnify_y


def bios_font(height):
    source, stride = (FONT_8, 8) if height == 8 else (FONT_16, 16)
    skip = (stride - height) // 2
    return Font(height, height - 2, 8, {
        index: Glyph(8, tuple(source[index * stride + skip:index * stride + skip + height]))
        for index in range(256)
    })


BIOS_FONTS = {i: bios_font(height) for i, height in enumerate((8, 14, 16), 1)}


def load_font(path):
    data = path.read_bytes()
    if len(data) < 84:
        raise ValueError("Truncated Flipper font")
    first, last = unpack_from("<HH", data, 36)
    cell_width = unpack_from("<H", data, 52)[0]
    widths, offsets, pixels, stride, height = unpack_from("<IIIHH", data, 68)
    stroke = data[:2] == b"\x60\xf0"
    if (not 0 <= first <= last <= 255 or not 1 <= height <= 256
            or not 0 <= cell_width <= 512 or not 84 <= offsets <= pixels <= len(data)):
        raise ValueError("Invalid Flipper font header")
    count = last - first + 1
    if offsets + 2 * (count + 1) > pixels:
        raise ValueError("Truncated Flipper font offsets")
    positions = unpack_from(f"<{count + 1}H", data, offsets)
    glyphs = {}
    if stroke:
        # Distributed stroke fonts count a final terminator word beyond the
        # vector payload. An extra entry in the width table identifies them.
        available = (len(data) - pixels) // 2
        if (offsets - widths == 2 * (count + 1) and stride == len(data) - pixels
                and positions[-1] == available + 1):
            positions = (*positions[:-1], available)
        if not 84 <= widths <= offsets - 2 * count or positions[-1] > available:
            raise ValueError("Invalid Flipper stroke font")
        advances = unpack_from(f"<{count}H", data, widths)
        for i, (start, end) in enumerate(zip(positions, positions[1:])):
            if not start <= end <= positions[-1] or advances[i] > 512:
                raise ValueError("Invalid stroke glyph")
            vectors = data[pixels + 2 * start:pixels + 2 * end]
            strokes = tuple((x & 127, y & 127, bool(x & 128))
                            for y, x in zip(vectors[::2], vectors[1::2]))
            glyphs[first + i] = Glyph(advances[i], strokes=strokes)
    else:
        if not 1 <= stride <= 8192 or pixels + stride * height > len(data):
            raise ValueError("Invalid Flipper bitmap font")
        for i, (start, end) in enumerate(zip(positions, positions[1:])):
            if not start <= end <= stride * 8 or end - start > 512:
                raise ValueError("Invalid bitmap glyph")
            rows = []
            for y in range(height):
                start_byte = pixels + y * stride
                row = 0
                for x in range(start, end):
                    row = (row << 1) | ((data[start_byte + x // 8] >> (7 - x % 8)) & 1)
                rows.append(row)
            glyphs[first + i] = Glyph(end - start, tuple(rows))
    cell_width = cell_width or max(glyph.width for glyph in glyphs.values())
    if not cell_width:
        raise ValueError("Invalid Flipper font width")
    return Font(height, unpack_from("<H", data, 40)[0] or unpack_from("<H", data, 42)[0],
                cell_width, glyphs, stroke)


class GraphicText:
    def __init__(self, flipper):
        self.flipper = flipper
        self.styles = {i: FontStyle(font) for i, font in BIOS_FONTS.items()}
        self.current = 1
        self.direction = 1
        self.justification = 0
        self.underline_enabled = 0
        self.position = (0, 0)
        self.say_errors = 0
        self.get_colors = (7, 0, 15, 0, 0, 7)
        self.get_caret = 1

    def _style(self, handle):
        return self.styles.get(handle or self.current)

    def open(self, name):
        handle = next((i for i in range(4, 32) if i not in self.styles), 0)
        if not handle:
            return 0
        try:
            path = FilePaths.native(name.strip())
            if not path.is_file() and name.startswith("\\") and not name.startswith("\\\\"):
                path = FilePaths.native(name.strip().lstrip("\\"))
            if not path.is_file() or path.stat().st_size > 2 * 1024 * 1024:
                return self.flipper.failure(16, 66, -1)
            font = load_font(path)
        except (OSError, ValueError):
            return self.flipper.failure(16, 66, -1)
        scale = 100 if font.stroke else 1
        self.styles[handle] = FontStyle(font, magnify_x=scale, magnify_y=scale)
        return handle

    def select(self, handle):
        if handle in self.styles:
            self.current = int(handle)
        else:
            self.flipper.failure(18, 68)
        return 0

    def close(self, handle):
        if handle in self.styles and handle >= 4:
            del self.styles[handle]
            if self.current == handle:
                self.current = 1

    def size(self, handle):
        style = self.styles.get(handle)
        if style is None:
            return self.flipper.failure(18, 65, 0)
        return (style.font.height - 1) // 2 if style.font.stroke else style.font.height

    def type(self, handle=0):
        style = self._style(handle)
        return int(style.font.stroke) if style is not None else -1

    @staticmethod
    def _query_or_set(style, attributes, values, references):
        for index, (attribute, value) in enumerate(zip(attributes, values), 1):
            if index in references:
                references[index].assign(getattr(style, attribute))
            else:
                setattr(style, attribute, int(value))

    def colors(self, handle, foreground, background=-1, *, references):
        style = self._style(handle)
        if style is None:
            return self.flipper.failure(18, 60, -1)
        self._query_or_set(style, ("foreground", "background"), (foreground, background), references)
        return 1

    def magnify(self, handle, width, height, *, references):
        style = self._style(handle)
        if style is None:
            return self.flipper.failure(18, 61, -1)
        limits = (32767, 32767) if style.font.stroke else (4, 10)
        if any(index not in references and (value is None or not 1 <= value <= limit)
               for index, (value, limit) in enumerate(zip((width, height), limits), 1)):
            return -1
        self._query_or_set(style, ("magnify_x", "magnify_y"), (width, height), references)
        return 1

    def set_underline(self, handle, location, thickness, color, *, references):
        style = self._style(handle)
        if style is None:
            return self.flipper.failure(18, 63, -1)
        result = list(style.underline)
        for index, value in enumerate((location, thickness, color)):
            if index + 1 in references:
                references[index + 1].assign(result[index])
            else:
                result[index] = int(value)
        style.underline = tuple(result)
        return 1

    def attribute(self, handle, name, value=None):
        style = self._style(handle)
        if style is None:
            return -1
        if value is not None:
            if name == "alignment" and not 0 <= value <= 3:
                return -1
            if name == "rotation":
                value %= 3600 if style.font.stroke else 4
            setattr(style, name, int(value))
        return getattr(style, name)

    def line_attribute(self, name, value=None):
        if value is not None:
            setattr(self, name, int(value))
        return getattr(self, name)

    @staticmethod
    def _glyphs(style, text):
        glyphs = style.font.glyphs
        return [glyphs.get(code, Glyph(0)) for code in text.encode("cp437", errors="replace")]

    def length(self, handle, text):
        style = self._style(handle)
        if style is None:
            return 0
        glyphs = self._glyphs(style, text)
        if not style.font.stroke and style.rotation % 2:
            return (style.y_units(style.font.height) + style.spacing) * len(glyphs)
        return sum(style.x_units(glyph.width) + style.spacing for glyph in glyphs)

    def fixed(self, row, column, handle, foreground=None, background=None, text=None, *, references):
        style = self._style(handle)
        if style is None:
            return 0
        cell_width, cell_height = style.font.cell_width, style.font.height
        if text is None:
            if 0 in references:
                references[0].assign(self.flipper.view.height // cell_height)
            if 1 in references:
                references[1].assign(self.flipper.view.width // cell_width)
            return 0
        self._paint(int(column) * cell_width, int(row) * cell_height, text, style,
                    (int(foreground), int(background)), fixed=True)
        return len(text)

    def say(self, x, y, text):
        if self.flipper.terminal.graphics is not self.flipper.screen:
            return 0
        self._paint(int(x), int(y), text[:120], self.styles[self.current])
        return 1

    def set_get_colors(self, *values):
        if len(values) != 6:
            raise ValueError("GET_COLOR requires six color values")
        self.get_colors = tuple(int(value) for value in values)

    def get_position(self, x, y):
        return tuple(int(value) if type(value) in NUMERIC_TYPES else current
                     for value, current in zip((x, y), self.position))

    def get_say(self, *args):
        text = args[-1]
        x, y = self.get_position(*(args[:-1] + (None,) * (3 - len(args))))
        self._paint(x, y, text, self.styles[self.current], self.get_colors[:2])

    def get_edit(self, x, y, text, picture, *, cancel_returns_none=False):
        if self.flipper.terminal.graphics is not self.flipper.screen or not text:
            return text
        x, y = self.get_position(x, y)
        mask = picture.strip().upper() or None
        if mask == "@!":
            mask = "!" * len(text)
        if mask is not None and not any(marker in "AX!9" for marker in mask):
            mask = None
        cell = SimpleNamespace(value=text)
        field = Get(y, x, cell, mask, None)
        editor = field.open_editor()
        style = self.styles[self.current]
        insert = False
        events = self.flipper.terminal.events()
        while True:
            self._paint_get(x, y, editor, style)
            event = next(events, None)
            if event is None:
                break
            key, _ = event
            if isinstance(key, GraphicsPointer):
                continue
            if key == "esc":
                if cancel_returns_none:
                    return None
                break
            if key in ("enter", "tab", "backtab", "up", "down"):
                editor.assign()
                break
            if key == "insert":
                insert = not insert
            else:
                editor.edit(key, insert=insert)
        self._paint(x, y, field.display_value(), style, self.get_colors[:2])
        return cell.value

    def _paint_get(self, x, y, editor, style):
        self._paint(x, y, editor.buffer, style, self.get_colors[4:])
        if not self.get_caret:
            return
        field = editor.field
        column = field.editable[editor.position]
        left = x + self.length(self.current, editor.buffer[:column])
        advance = max(1, self.length(self.current, editor.buffer[column:column + 1]))
        height = style.y_units(style.font.height)
        alignment = (0, height // 2, style.y_units(style.font.baseline), height - 1)[style.alignment]
        flipper = self.flipper
        color = flipper.color(self.get_colors[2])
        for px in range(left, left + advance):
            flipper._draw(px, y + height - alignment - 1, color)
        flipper.terminal.render_graphics()

    def _paint(self, x, y, text, style, colors=None, *, fixed=False, render=True):
        flipper = self.flipper
        if flipper.terminal.graphics is not flipper.screen:
            return
        foreground, background = colors if colors is not None else (style.foreground, style.background)
        foreground = flipper.color(foreground)
        background = flipper.color(background) if background >= 0 else None
        glyphs = self._glyphs(style, text)
        height = style.font.height if fixed else style.y_units(style.font.height)
        widths = [style.font.cell_width if fixed else style.x_units(glyph.width) + style.spacing for glyph in glyphs]
        vertical_bitmap = not fixed and not style.font.stroke and style.rotation % 2
        advance = [height + style.spacing] * len(glyphs) if vertical_bitmap else widths
        length = sum(advance)
        alignment = 0 if fixed else (0, height // 2, style.y_units(style.font.baseline), height - 1)[style.alignment]
        heading = (1, 0) if fixed else ((-1, 0), (1, 0), (0, -1), (0, 1))[self.direction % 4]
        justification = 0 if fixed else (0, length // 2, length)[self.justification % 3]
        offset = -justification
        angle = radians(0 if fixed else style.rotation / 10 if style.font.stroke else style.rotation * 90)
        cosine, sine = cos(angle), sin(angle)

        def transform(left, right, dx, dy):
            dy -= alignment
            if not style.font.stroke:
                rotation = 0 if fixed else style.rotation
                tx, ty = ((dx, dy), (dy, dx), (dx, -dy), (-dy, dx))[rotation]
                return left + tx, right + ty
            return (left + round(dx * cosine + dy * sine),
                    right + round(-dx * sine + dy * cosine))

        for glyph, width, distance in zip(glyphs, widths, advance):
            left, top = x + offset * heading[0], y + offset * heading[1]
            if style.font.stroke:
                previous = None
                for sx, sy, draw in glyph.strokes:
                    point = transform(left, top, style.x_units(2 * sx), style.y_units(sy))
                    if draw and previous is not None:
                        for px, py in flipper._line_points(*previous, *point, 0xFFFF):
                            flipper._draw(px, py, foreground)
                    previous = point
            else:
                mx, my = (1, 1) if fixed else (style.magnify_x, style.magnify_y)
                for dy in range(height):
                    row = glyph.rows[dy // my] if glyph.rows else 0
                    for dx in range(max(0, width + int(vertical_bitmap))):
                        bit = glyph.width - 1 - dx // mx
                        color = foreground if bit >= 0 and row & (1 << bit) else background
                        if color is not None:
                            flipper._draw(*transform(left, top, dx, dy), color)
            offset += distance

        if not fixed and self.underline_enabled and length > 0:
            location, thickness, color = style.underline
            end_x, end_y = x + length * heading[0], y + length * heading[1]
            for i in range(min(256, max(0, thickness))):
                delta = style.y_units(style.font.baseline) - alignment + location + i
                for px, py in flipper._line_points(x, y + delta, end_x, end_y + delta, 0xFFFF):
                    flipper._draw(px, py, flipper.color(color))
        self.position = x + offset * heading[0], y + offset * heading[1]
        if render:
            flipper.terminal.render_graphics()

    def format(self, text):
        for index, part in enumerate(text.split("|")):
            if index % 2 == 0:
                if part:
                    self.say(*self.position, part)
                continue
            while part.strip():
                part = part.lstrip()
                match = FORMAT_CODE.match(part)
                if match is None:
                    if self.say_errors:
                        raise ValueError("Unrecognized SAY_FMT format code")
                    break
                token = match.group().upper()
                part = part[match.end():]
                self._format_token(token)

    def _format_token(self, token):
        if token.startswith("("):
            self.position = tuple(int(value) for value in token[1:-1].split(","))
        elif token.startswith("CF"):
            self.select(int(token[2:]))
        elif token.startswith(("KF", "KB", "SP", "R")):
            fields = {"KF": "foreground", "KB": "background", "SP": "spacing", "R": "rotation"}
            prefix = "R" if token.startswith("R") else token[:2]
            self.attribute(self.current, fields[prefix], int(token[len(prefix):]))
        elif token in ("DL", "DR", "DU", "DD"):
            self.direction = ("DL", "DR", "DU", "DD").index(token)
        elif token in ("JS", "JC", "JE"):
            self.justification = ("JS", "JC", "JE").index(token)
        elif token == "UN":
            self.underline_enabled = 1 - bool(self.underline_enabled)
        else:
            self.attribute(self.current, "alignment", ("AT", "AM", "AB", "A").index(token))


FORMAT_CODE = re.compile(r"\(\s*-?\d+\s*,\s*-?\d+\s*\)|(?:CF|KF|KB|SP|R)-?\d+|D[LRUD]|J[SCE]|UN|A[TMB]?",
                         re.IGNORECASE)
