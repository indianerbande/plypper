"""Text-mode VGA state used by the CA-Clipper Tools extended screen driver."""

from .flipper_rom import FONT_8, FONT_16
from .numeric import NUMERIC_TYPES
from .storage import data_path


MODES = {
    0: ("CGA40(.T.)", 25, 40, 16), 1: ("CGA40()", 25, 40, 16),
    2: ("CGA80(.T.)", 25, 80, 16), 3: ("CGA80()", 25, 80, 16),
    7: ("MONOCHROME()", 25, 80, 16),
    299: ("EGA43()", 43, 80, 8), 284: ("VGA28()", 28, 80, 14), 306: ("VGA50()", 50, 80, 8),
}
DEFAULT_MAPPING = (*range(6), 20, 7, *range(56, 64))
MONO_MAPPING = (0, *(8,) * 7, 16, *(24,) * 7)
MONO_BIOS_MAPPING = (0, 3, 5, 7, *(8,) * 4, 16, *(24,) * 7)


def integer(value, default=0):
    return int(value) if type(value) in NUMERIC_TYPES else default


def ega_color(index):
    return tuple(42 * ((index >> bit) & 1) + 21 * ((index >> (bit + 3)) & 1)
                 for bit in (2, 1, 0))


def color_index(value):
    if type(value) in NUMERIC_TYPES:
        return int(value) & 255
    if isinstance(value, str) and value:
        from .tool_screen import color_to_number
        if all(char in "NBGWR+*" for char in value.upper()):
            return color_to_number(value)
    return None


class Video:
    def __init__(self, mode, screen_mode=None):
        self.screen_mode = {28: 284, 43: 299, 50: 306}.get(mode[0], 3) if screen_mode is None else screen_mode
        self.grid = mode
        self.origin = [0, 0]
        self.scroll_border = [None, None]
        self.visible = self.writing = 0
        self.pages = {}
        self.redirected = False
        self.color_slot = 0
        self.lines = 0
        self.line_count = 0
        self.tabs = ""
        self.fonts = {}
        self.changed_fonts = set()
        self.selected = (1, 1)
        self.height = MODES[self.screen_mode][3]
        self.reset_palette(bios=True)

    @property
    def default_mapping(self):
        return MONO_MAPPING if self.screen_mode == 7 else DEFAULT_MAPPING

    def default_color(self, index):
        if self.screen_mode == 7:
            level = (0, 42, 42, 63)[(index >> 3) & 3]
            return level, level, level
        red, green, blue = ega_color(index)
        if self.screen_mode in (0, 2):
            level = (30 * red + 59 * green + 11 * blue + 50) // 100
            return level, level, level
        return red, green, blue

    def reset_palette(self, *, bios=False):
        self.custom_palette = self.screen_mode in (0, 2, 7)
        self.mapping = list(MONO_BIOS_MAPPING if bios and self.screen_mode == 7 else self.default_mapping)
        self.dac = [self.default_color(index) for index in range(64)] + [(0, 0, 0)] * 192

    def palette(self):
        return tuple("#%02x%02x%02x" % tuple((v << 2) | (v >> 4) for v in self.dac[index])
                     for index in self.mapping)

    def rom_font(self):
        if self.height == 8:
            return FONT_8
        if self.height == 16:
            return FONT_16
        skip = (16 - self.height) // 2
        if skip >= 0:
            return b"".join(FONT_16[i + skip:i + skip + self.height] for i in range(0, len(FONT_16), 16))
        return b"".join(FONT_16[i:i + 16].ljust(self.height, b"\0") for i in range(0, len(FONT_16), 16))

    def font(self, bank):
        if bank not in self.fonts:
            self.fonts[bank] = bytearray(self.rom_font() if bank == 1 else bytes(256 * self.height))
        return self.fonts[bank]

    def page(self, terminal, number, fill=" ", attr=7):
        if number not in self.pages:
            rows, cols = terminal.physical_mode
            self.pages[number] = type(terminal.base)(
                0, 0, [fill * cols for _ in range(rows)], [bytearray([attr]) * cols for _ in range(rows)])
        return self.pages[number]

    def switch(self, terminal, surface):
        terminal.base.cursor = terminal.row, terminal.col
        terminal.base.last_row = terminal.last_row
        terminal.base = surface
        terminal.rows, terminal.attributes = surface.rows, surface.attributes
        terminal.row, terminal.col = surface.cursor
        terminal.last_row = surface.last_row
        terminal.render_screen()

    def resize_pages(self, terminal, rows, columns, attribute):
        surfaces = {id(surface): surface for surface in self.pages.values()}
        surfaces[id(terminal.base)] = terminal.base
        fill = bytes([attribute])
        for surface in surfaces.values():
            surface.rows[:] = [line[:columns].ljust(columns) for line in surface.rows[:rows]]
            surface.attributes[:] = [line[:columns].ljust(columns, fill) for line in surface.attributes[:rows]]
            missing = rows - len(surface.rows)
            surface.rows.extend([" " * columns] * missing)
            surface.attributes.extend(bytearray(fill) * columns for _ in range(missing))
            y, x = surface.cursor
            surface.cursor = min(y, rows - 1), min(x, columns - 1)
            if surface.last_row is not None:
                surface.last_row = min(surface.last_row, rows - 1)

    def visible_cells(self, terminal):
        if self.visible == self.writing and not self.redirected:
            lines, attrs = terminal.composed_screen()
        else:
            surface = self.pages[self.visible]
            lines, attrs = surface.rows, surface.attributes
        row, col = self.origin
        height, width = self.grid
        if (row, col) == (0, 0) and len(lines) == height and len(lines[0]) == width:
            return lines, attrs
        visible = [line[col:col + width].ljust(width) for line in lines[row:row + height]]
        colors = [line[col:col + width].ljust(width, b"\x07") for line in attrs[row:row + height]]
        visible.extend([" " * width] * (height - len(visible)))
        colors.extend(bytearray([7]) * width for _ in range(height - len(colors)))
        return visible, colors

    def track_cursor(self, terminal):
        if terminal.active_window:
            return False
        previous = self.origin.copy()
        for axis, pos in enumerate((terminal.row, terminal.col)):
            border = self.scroll_border[axis]
            if border is None:
                continue
            extent = self.grid[axis]
            origin = self.origin[axis]
            if pos < origin + border:
                origin = pos - border
            elif pos >= origin + extent - border:
                origin = pos - extent + border + 1
            else:
                continue
            self.origin[axis] = max(0, min(origin, terminal.physical_mode[axis] - extent))
        return self.origin != previous

    def displayed_cursor(self, terminal):
        if self.redirected or self.visible != self.writing:
            row, col = self.pages[self.visible].cursor
        else:
            row, col = terminal.physical_cursor
        return row - self.origin[0], col - self.origin[1]

    def tab_fill(self, column):
        pairs = self.tabs.encode("cp437")
        previous = position = 0
        for position, char in zip(pairs[::2], pairs[1::2]):
            if position > column:
                return bytes([char]).decode("cp437") * (position - column)
            step = position - previous
            previous = position
        if pairs and step > 0:
            return bytes([pairs[-1]]).decode("cp437") * (step - (column - position) % step)
        return ""


def video_mode(terminal, mode):
    if terminal.windows or mode not in MODES:
        return False
    _, rows, cols, _ = MODES[mode]
    previous = terminal.video
    terminal.video = Video((rows, cols), mode)
    terminal.video.tabs, terminal.video.lines = previous.tabs, previous.lines
    terminal.row_count, terminal.column_count = rows, cols
    terminal.window_board = None
    terminal.clear()
    return True


def max_page(terminal):
    rows, cols = terminal.physical_mode
    return min(7, 16384 // (rows * cols) - 1)


def set_page(terminal, number=None, hidden=False):
    video = terminal.video
    number = integer(number)
    if terminal.windows or video.redirected or not 0 <= number <= max_page(terminal):
        return False
    video.pages[video.writing] = terminal.base
    if hidden is not True:
        video.visible = number
    video.writing = number
    video.switch(terminal, video.page(terminal, number))
    return True


def page_copy(terminal, source=None, target=None):
    video = terminal.video
    source, target = integer(source), integer(target)
    if source == target or terminal.windows or video.redirected or not (
            0 <= source <= max_page(terminal) and 0 <= target <= max_page(terminal)):
        return False
    video.pages[video.writing] = terminal.base
    src, dst = video.page(terminal, source), video.page(terminal, target)
    dst.rows[:] = src.rows
    dst.attributes[:] = [row.copy() for row in src.attributes]
    if target == video.visible:
        terminal.render_screen()
    return True


def set_scrstr(terminal, enabled=False):
    video = terminal.video
    if terminal.active_window:
        return False
    enabled = enabled is True
    if enabled != video.redirected:
        video.redirected = enabled
        if enabled:
            video.pages[video.writing] = terminal.base
            video.switch(terminal, video.page(terminal, -1, bytes([terminal.clear_character]).decode("cp437"), terminal.clear_attribute))
        else:
            video.pages.pop(-1, None)
            video.switch(terminal, video.pages[video.writing])
    return enabled


def set_maximum(terminal, axis, last=None, border=None):
    if terminal.windows or terminal.video.redirected:
        return False
    value = integer(last, -1)
    if axis == 1 and (value < 1 or value > 253 or not value % 2):
        return False
    dimensions = list(terminal.physical_mode)
    dimensions[axis] = value + 1
    valid = 0 <= value <= 254 and dimensions[0] * dimensions[1] <= 16384
    if not valid:
        if axis:
            return False
        dimensions[axis] = terminal.video.grid[axis]
    height, width = dimensions
    video = terminal.video
    video.resize_pages(terminal, height, width, 7)
    terminal.row_count, terminal.column_count = dimensions
    terminal.row, terminal.col = min(terminal.row, height - 1), min(terminal.col, width - 1)
    video.scroll_border[axis] = None if border is None else max(0, min(integer(border), video.grid[axis] // 2))
    terminal.render_screen()
    return valid


def first(terminal, axis, position=None):
    video = terminal.video
    previous = video.origin[axis]
    if type(position) in NUMERIC_TYPES:
        video.origin[axis] = max(0, min(int(position), terminal.physical_mode[axis] - video.grid[axis]))
        if previous != video.origin[axis]:
            terminal.render_screen()
    return previous


def set_rc(terminal, row=None, col=None):
    terminal.cursor(max(0, min(integer(row, terminal.row), terminal.row_count)),
                    max(0, min(integer(col, terminal.col), terminal.column_count)))
    return ""


def set_tab(terminal, table=None):
    if type(table) in NUMERIC_TYPES:
        table = bytes((int(table) & 255, terminal.clear_character)).decode("cp437")
    elif isinstance(table, str):
        table = table[:32]
        if len(table) % 2:
            table += bytes([terminal.clear_character]).decode("cp437")
    else:
        table = ""
    positions = table[::2].encode("cp437")
    terminal.video.tabs = table if list(positions) == sorted(positions) else ""
    return bool(terminal.video.tabs)


def set_lines(terminal, count=None):
    terminal.video.lines = integer(count)
    terminal.video.line_count = 0
    return ""


def select_color(terminal, slot):
    terminal.video.color_slot = slot
    return ""


def ega_palette(terminal, color=None, palette=None):
    video = terminal.video
    if color is None:
        video.mapping = list(video.default_mapping)
    else:
        index = color_index(color)
        if index is None or index > 15:
            return False
        if palette is None:
            palette = video.default_mapping[index]
        elif isinstance(palette, str):
            other = color_index(palette)
            if other is None or other > 15:
                return False
            palette = video.default_mapping[other]
        video.mapping[index] = integer(palette) & 63
    video.custom_palette = True
    terminal.render_screen()
    return True


def dac_index(video, value):
    index = color_index(value)
    if index is None:
        return None
    return video.mapping[index] if index < 16 else index


def vga_palette(terminal, color=None, red=None, green=None, blue=None):
    video = terminal.video
    if color is None:
        video.reset_palette()
    else:
        index = dac_index(video, color)
        if index is None:
            return False
        video.custom_palette = True
        video.dac[index] = (video.default_color(index) if red is None else
                            tuple(integer(v) & 63 for v in (red, green, blue)))
    terminal.render_screen()
    return True


def get_vga(terminal, color=None, channel=None):
    index = dac_index(terminal.video, color)
    if index is None or not isinstance(channel, str) or channel.upper() not in ("R", "G", "B"):
        return -1
    return terminal.video.dac[index]["RGB".index(channel.upper())]


def font_area(value):
    return integer(value, 1) or 1


def get_font(terminal, area=None):
    area = font_area(area)
    return terminal.video.font(area).decode("cp437") if 1 <= area <= 8 else ""


def font_select(terminal, normal=None, bright=None):
    normal, bright = font_area(normal), font_area(bright if bright is not None else normal)
    if not (1 <= normal <= 8 and 1 <= bright <= 8):
        return -1
    terminal.video.selected = normal, bright
    terminal.render_screen()
    return 0


def set_font(terminal, data=None, area=None, offset=None, count=None):
    video = terminal.video
    area = font_area(area)
    if not 1 <= area <= 8:
        return -1
    data = data.encode("cp437") if isinstance(data, str) else b""
    if offset is True:
        height, remainder = divmod(len(data), 256)
        if remainder or not 1 <= height <= 32:
            return -3
        if height != video.height:
            if terminal.windows or video.redirected:
                return -4
            mode = {8: 306, 14: 284}.get(height, 3)
            video_mode(terminal, mode)
            video = terminal.video
            video.height = height
            if height not in (8, 14, 16):
                rows = max(1, 400 // height)
                video.grid = rows, terminal.column_count
                terminal.row_count = rows
                terminal.clear()
        offset = 0
    start, size = integer(offset), integer(count, 256)
    if not 0 <= start < 256 or not 0 <= size <= 256 - start:
        return -1
    if not data or len(data) < size * video.height:
        return -3
    begin, length = start * video.height, size * video.height
    video.font(area)[begin:begin + length] = data[:length]
    video.changed_fonts.add(area)
    terminal.render_screen()
    return 0


def font_load(terminal, filename=None, area=None, offset=None, count=None):
    try:
        data = data_path(filename.replace("\\", "/"), "").read_bytes() if isinstance(filename, str) else b""
    except OSError:
        return -3
    if len(data) % 256 or not 1 <= len(data) // 256 <= 32:
        return -2
    if offset is not True:
        height = len(data) // 256
        if height != terminal.video.height:
            return -2
        data = data[integer(offset) * height:]
    return set_font(terminal, data.decode("cp437"), area, offset, count)


def font_reset(terminal):
    video = terminal.video
    if video.height not in (8, 14, 16):
        return False
    video.fonts.pop(1, None)
    video.changed_fonts.discard(1)
    video.selected = (1, 1)
    video.reset_palette()
    terminal.render_screen()
    return True


def font_rotate(value=None, direction=None, height=None, offset=None):
    if not isinstance(value, str):
        return ""
    data = bytearray(value.encode("cp437"))
    height, offset = integer(height), integer(offset)
    if direction == 2:
        data = bytearray(int(f"{byte:08b}"[::-1], 2) for byte in data)
    elif height > 0 and direction in (1, 3):
        for index in range(0, len(data) - height + 1, height):
            glyph = data[index:index + height]
            if direction == 3:
                data[index:index + height] = glyph[::-1]
            elif 0 <= offset <= height - 8:
                square = glyph[offset:offset + 8]
                rotated = bytes(sum(((byte >> bit) & 1) << (7 - y) for y, byte in enumerate(square))
                                for bit in range(8))
                data[index:index + height] = bytes(offset) + rotated + bytes(height - offset - 8)
    return data.decode("cp437")


VIDEO_FUNCTIONS = {
    "CGA40": lambda t, mono=False: video_mode(t, 0 if mono is True else 1),
    "CGA80": lambda t, mono=False: video_mode(t, 2 if mono is True else 3),
    "EGA43": lambda t: video_mode(t, 299), "MONOCHROME": lambda t: video_mode(t, 7),
    "VGA28": lambda t: video_mode(t, 284), "VGA50": lambda t: video_mode(t, 306),
    "GETMODE": lambda t: MODES[t.video.screen_mode][0], "CHARPIX": lambda t: t.video.height,
    "VIDEOTYPE": lambda t: 127, "VIDEOSETUP": lambda t: 2, "MONISWITCH": lambda t: False,
    "VIDEOINIT": lambda t: None, "MAXFONT": lambda t: 8, "GETFONT": get_font,
    "SETFONT": set_font, "FONTLOAD": font_load, "FONTSELECT": font_select, "FONTRESET": font_reset,
    "GETVGAPAL": get_vga, "EGAPALETTE": ega_palette, "VGAPALETTE": vga_palette,
    "MAXPAGE": max_page, "SETPAGE": set_page, "PAGECOPY": page_copy,
    "GETPAGE": lambda t, hidden=False: t.video.writing if hidden is True else t.video.visible,
    "SETSCRSTR": set_scrstr, "GETSCRSTR": lambda t: t.save(0, 0, t.row_count - 1, t.column_count - 1)
        if t.video.redirected else "",
    "SETMAXCOL": lambda t, *args: set_maximum(t, 1, *args), "SETMAXROW": lambda t, *args: set_maximum(t, 0, *args),
    "FIRSTCOL": lambda t, position=None: first(t, 1, position), "FIRSTROW": lambda t, position=None: first(t, 0, position),
    "SETTAB": set_tab, "GETTAB": lambda t: t.video.tabs, "SETLINES": set_lines, "GETLINES": lambda t: t.video.lines,
    "GETCURSOR": lambda t, insert=False: 2 if insert is True else t.cursor_style, "SETRC": set_rc,
    "STANDARD": lambda t: select_color(t, 0), "ENHANCED": lambda t: select_color(t, 1),
    "UNSELECTED": lambda t: select_color(t, 4),
}
