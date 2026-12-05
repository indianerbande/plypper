"""A DOS-style text screen and native terminal keyboard input."""

import codecs
from collections import deque
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from datetime import datetime
from itertools import groupby, islice
from operator import itemgetter
import os
import sys
from time import monotonic, sleep

from .numeric import NUMERIC_TYPES
from .tool_keyboard import ToolsKeyboard, bios_word
from .tool_video import Video, video_mode


TEXT_MODES = {
    f"{columns}x{rows}": (rows, columns)
    for columns in (80, 132)
    for rows in (25, 43, 50)
}
DEFAULT_TEXT_MODE = "80x25"
NORMAL = 0x07
REVERSE = 0x70
COLOR_NAMES = ("N", "B", "G", "BG", "R", "BR", "GR", "W")
COLOR_ALIASES = {"RG": "GR", "GB": "BG", "RB": "BR"}
VGA_PALETTE = ("#000000", "#0000aa", "#00aa00", "#00aaaa", "#aa0000", "#aa00aa", "#aa5500", "#aaaaaa",
               "#555555", "#5555ff", "#55ff55", "#55ffff", "#ff5555", "#ff55ff", "#ffff55", "#ffffff")
DEFAULT_COLORS = (NORMAL, REVERSE, 0, 0, REVERSE)
ANSI_BASE = (30, 34, 32, 36, 31, 35, 33, 37)
ALT_LETTER_SCANS = {
    **{letter: scan for scan, letter in enumerate("qwertyuiop", 0x10)},
    **{letter: scan for scan, letter in enumerate("asdfghjkl", 0x1e)},
    **{letter: scan for scan, letter in enumerate("zxcvbnm", 0x2c)},
}
WINDOW_DIRECTIONS = {
    "up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1),
    "home": (-1, -2), "pageup": (-1, 2), "end": (1, -2), "pagedown": (1, 2),
}
KEY_CODES = {
    "caps-lock": 0, "num-lock": 0, "scroll-lock": 0, "keypad-plus": 43,
    "home": 1, "ctrl-right": 2, "pagedown": 3, "right": 4, "up": 5, "end": 6, "delete": 7,
    "backspace": 8, "tab": 9, "enter": 13, "pageup": 18, "left": 19,
    "insert": 22, "ctrl-end": 23, "down": 24, "ctrl-left": 26, "esc": 27, "ctrl-home": 29,
    "ctrl-pagedown": 30, "ctrl-pageup": 31, "backtab": 271,
    **{f"ctrl-{letter}": ord(letter) - 96 for letter in "abcdefghijklmnopqrstuvwxyz"},
    **{f"alt-{letter}": scan + 256 for letter, scan in ALT_LETTER_SCANS.items()},
    **{f"f{number}": code for number, code in enumerate((28, *range(-1, -10, -1), -40, -41), 1)},
}
CONTROL_KEYS = {
    **{bytes((code,)): key for key, code in KEY_CODES.items() if key.startswith("ctrl-") and len(key) == 6},
    b"\r": "enter", b"\n": "enter", b"\t": "tab",
    b"\b": "backspace", b"\x7f": "backspace", b"\x1b": "esc", b"\x16": "insert",
}
ANSI_KEYS = {
    b"57359u": "scroll-lock", b"k": "keypad-plus",
    b"D": "left", b"C": "right", b"H": "home", b"F": "end", b"2~": "insert", b"3~": "delete",
    b"A": "up", b"B": "down", b"Z": "backtab",
    b"1~": "home", b"4~": "end", b"5~": "pageup", b"6~": "pagedown",
    b"1;5H": "ctrl-home", b"1;5F": "ctrl-end", b"5;5~": "ctrl-pageup", b"6;5~": "ctrl-pagedown",
    b"1;5D": "ctrl-left", b"1;5C": "ctrl-right",
    b"P": "f1", b"Q": "f2", b"R": "f3", b"S": "f4",
    **{f"{number}~".encode(): f"f{key}" for key, number in
       enumerate((11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 23, 24), 1)},
    **{f"{ord(letter)};3u".encode(): f"alt-{letter}" for letter in ALT_LETTER_SCANS},
}
WINDOWS_KEYS = {
    "K": "left", "M": "right", "G": "home", "O": "end", "R": "insert", "S": "delete",
    "H": "up", "P": "down", "\x0f": "backtab",
    "I": "pageup", "Q": "pagedown",
    "w": "ctrl-home", "u": "ctrl-end", "\x84": "ctrl-pageup", "v": "ctrl-pagedown",
    "s": "ctrl-left", "t": "ctrl-right",
    **{chr(scan): f"f{key}" for key, scan in enumerate((*range(0x3b, 0x45), 0x85, 0x86), 1)},
    **{chr(scan): f"alt-{letter}" for letter, scan in ALT_LETTER_SCANS.items()},
}


ASCII_SCANS = {
    **ALT_LETTER_SCANS,
    **{c: scan for scan, c in enumerate("1234567890-=", 2)},
    **{c: scan for scan, c in enumerate("!@#$%^&*()_+", 2)},
    **dict(zip("[]{};:'\"`~\\|,<.>/? ", (26, 27, 26, 27, 39, 39, 40, 40, 41, 41, 43, 43, 51, 51, 52, 52, 53, 53, 57))),
}
ASCII_CONTROLS = {"enter", "esc", "backspace", "tab"}
SPECIAL_SCANS = {**{key: ord(char) for char, key in WINDOWS_KEYS.items()},
                 "enter": 28, "esc": 1, "backspace": 14, "tab": 15, "scroll-lock": 70}


def color_attribute(text):
    content = "".join(text.upper().split())
    if content == "I":
        return 0x70
    bright = "+" in content
    blink = "*" in content
    foreground, _, background = content.replace("+", "").replace("*", "").partition("/")
    foreground = COLOR_ALIASES.get(foreground, foreground)
    background = COLOR_ALIASES.get(background, background)
    if foreground not in COLOR_NAMES or (background and background not in COLOR_NAMES):
        raise ValueError(f"Invalid Clipper color: {text}")
    return (COLOR_NAMES.index(foreground) | (COLOR_NAMES.index(background or "N") << 4)
            | (0x08 if bright else 0) | (0x80 if blink else 0))


def color_text(attribute):
    foreground = COLOR_NAMES[attribute & 7]
    background = COLOR_NAMES[(attribute >> 4) & 7]
    return foreground + ("*" if attribute & 128 else "") + ("+" if attribute & 8 else "") + "/" + background


def background_index(attribute, blink_enabled):
    return (attribute >> 4) & (7 if blink_enabled else 15)


def ansi_color(attribute, blink_enabled=True):
    foreground = ANSI_BASE[attribute & 7] + (60 if attribute & 8 else 0)
    background = background_index(attribute, blink_enabled)
    ansi_background = ANSI_BASE[background & 7] + (70 if background & 8 else 10)
    blink = ";5" if blink_enabled and attribute & 128 else ""
    return f"\x1b[{foreground};{ansi_background}{blink}m"


@dataclass
class GraphicsPointer:
    x: int
    y: int
    buttons: int


@dataclass
class TextSurface:
    top: int
    left: int
    rows: list[str]
    attributes: list[bytearray]
    cursor: tuple[int, int] = (0, 0)
    last_row: int | None = None
    margins: tuple[int, int, int, int] = (0, 0, 0, 0)
    shadow: int = -1

    @property
    def bounds(self):
        return self.top, self.left, self.top + len(self.rows) - 1, self.left + len(self.rows[0]) - 1

    @property
    def work_area(self):
        top, left, bottom, right = self.margins
        return top, left, len(self.rows) - bottom - 1, len(self.rows[0]) - right - 1


class Terminal:
    def __init__(self, mode=TEXT_MODES[DEFAULT_TEXT_MODE]):
        if mode not in TEXT_MODES.values():
            raise ValueError(f"Unsupported text mode: {mode}")
        self.display = sys.stdout is not None and sys.stdout.isatty()
        self.ansi_stream = sys.stdout
        self.row_count, self.column_count = mode
        self.video = Video(mode)
        self.colors = list(DEFAULT_COLORS)
        self.blink_enabled = True
        self.suppress_snow = False
        self.display_depth = 0
        self.clear_attribute = NORMAL
        self.saved_cursor = (0, 0)
        self.clear_character = 255
        self.reset_cells()
        self.last_row = None
        self.base = TextSurface(0, 0, self.rows, self.attributes)
        self.windows = {}
        self.active_window = 0
        self.window_board = None
        self.window_mode = (False, False, False, False)
        self.window_move_enabled = True
        self.window_steps = (2, 5)
        self.scroll_lock = False
        self.move_origin = None
        self.window_shadow = -1
        self.box_grow_delay = 0
        self.pending = b""
        self.windows_mode = None
        self.input_mode = ExitStack()
        self.key_reader = None
        self.physical_reader = None
        self.injected_keys = deque()
        self.tools_keyboard = ToolsKeyboard()
        self.key_indicator_update = 0
        self.typeahead = 50
        self.cursor_style = 1
        self.last_key = 0
        self.text_pointer_handler = None
        self.bell_settings = (880, 30)
        self.graphics = None
        self.clock = None
        self.local_now = datetime.now

    def set_graphics(self, screen):
        if screen is not None:
            raise ValueError("Flipper graphics require the IDE or --text-panel")

    def render_graphics(self):
        pass

    def reset_cells(self):
        self.rows = [" " * self.column_count for _ in range(self.row_count)]
        self.attributes = [bytearray([self.standard]) * self.column_count for _ in range(self.row_count)]
        self.row = self.col = 0

    @property
    def standard(self):
        return self.colors[self.video.color_slot]

    @property
    def enhanced(self):
        return self.colors[1]

    def set_color(self, value=None):
        previous = ",".join(map(color_text, self.colors))
        self.video.color_slot = 0
        if value:
            entries = value.strip().strip("'\"").split(",")
            revised = self.colors.copy()
            revised.extend([0] * max(0, len(entries) - len(revised)))
            for index, entry in enumerate(entries):
                if entry.strip():
                    revised[index] = color_attribute(entry)
            if len(entries) < 5 or not entries[4].strip():
                revised[4] = revised[1]
            self.colors = revised
        return previous

    def color_select(self, slot=None):
        slot = int(slot) & 0xFFFF if type(slot) in NUMERIC_TYPES else 0
        if slot < len(self.colors):
            self.video.color_slot = slot

    def is_default_color(self):
        return tuple(self.colors) == DEFAULT_COLORS

    def set_blink(self, enabled=None):
        previous = self.blink_enabled
        if type(enabled) is bool and enabled != previous:
            self.blink_enabled = enabled
            self.refresh_display()
        return previous

    def begin_display(self):
        self.display_depth += 1

    def end_display(self):
        if self.display_depth:
            self.display_depth -= 1
            if not self.display_depth:
                self.emit("\x1b[?25h" if self.cursor_style else "\x1b[?25l")
                self.refresh_display()

    def refresh_display(self):
        self.render_screen()

    def set_mode(self, rows, columns):
        if type(rows) is not int or type(columns) is not int or (rows, columns) not in TEXT_MODES.values():
            return False
        if (rows, columns) != self.physical_mode:
            self.close_all_windows()
            self.window_board = None
            self.video = Video((rows, columns))
            self.row_count, self.column_count = rows, columns
            self.clear()
        return True

    def get_dos_mode(self):
        return self.video.screen_mode

    def no_snow(self, enabled=None):
        previous = self.suppress_snow
        if type(enabled) is bool:
            self.suppress_snow = enabled
        return previous

    def set_dos_mode(self, mode):
        return video_mode(self, mode)

    def show_time(self, row=None, col=None, short=False, color=None, twelve_hour=False):
        self.clock = None if row is None or col is None else (
            int(row), int(col), short, self.standard if color is None else color_attribute(color), twelve_hour,
        )
        self.render_screen()
        return ""

    def clock_text(self):
        _, _, short, _, twelve_hour = self.clock
        hour = "%I" if twelve_hour else "%H"
        return self.local_now().strftime(hour + (":%M" if short else ":%M:%S"))

    def compose_clock(self, rows, attributes):
        if self.clock is None:
            return rows, attributes
        row, col, _, color, _ = self.clock
        if not 0 <= row < len(rows) or not 0 <= col < len(rows[row]):
            return rows, attributes
        text = self.clock_text()[:len(rows[row]) - col]
        end = col + len(text)
        rows, attributes = rows.copy(), attributes.copy()
        rows[row] = rows[row][:col] + text + rows[row][end:]
        attributes[row] = attributes[row].copy()
        attributes[row][col:end] = bytes((color,)) * len(text)
        return rows, attributes

    def probe_ansi(self):
        if self.ansi_stream is not None:
            self.ansi_stream.write("\x1b[s")
            self.ansi_stream.flush()
        return True

    def emit(self, text):
        if self.display and not self.display_depth:
            if os.name == "nt" and self.windows_mode is None:
                self.enable_windows_output()
            sys.stdout.write(text)
            sys.stdout.flush()

    def enable_windows_output(self):
        import ctypes
        import msvcrt
        from ctypes import wintypes

        kernel = ctypes.windll.kernel32
        handle = wintypes.HANDLE(msvcrt.get_osfhandle(sys.stdout.fileno()))
        previous = wintypes.DWORD()
        if kernel.GetConsoleMode(handle, ctypes.byref(previous)):
            if kernel.SetConsoleMode(handle, previous.value | 4):
                self.windows_mode = handle, previous.value

    def clear(self):
        if self.active_window:
            top, left, bottom, right = self.surface.work_area
            fill = bytes((self.clear_character,)).decode("cp437") * (right - left + 1)
            for row in range(top, bottom + 1):
                self.write_cells(self.surface, row, left, fill, self.standard)
            self.row = self.col = 0
        else:
            self.reset_cells()
            self.base.rows, self.base.attributes = self.rows, self.attributes
        self.last_row = 0
        self.redraw_screen()

    def render_clear(self):
        paint = "\x1b[2J\x1b[H"
        self.emit(paint if self.standard == NORMAL else ansi_color(self.standard, self.blink_enabled) + paint + "\x1b[0m")

    def cursor(self, row, col):
        self.row, self.col = row, col
        if self.video.track_cursor(self):
            self.render_screen()
        else:
            self.render_cursor()

    def render_cursor(self):
        row, col = self.video.displayed_cursor(self)
        rows, columns = self.video.grid
        if 0 <= row < rows and 0 <= col < columns:
            self.emit(f"\x1b[{row + 1};{col + 1}H")

    def set_cursor_style(self, value=None):
        previous = self.cursor_style
        if type(value) is int and 0 <= value <= 4:
            self.cursor_style = value
            self.emit("\x1b[?25h" if value else "\x1b[?25l")
            self.render_cursor()
        return previous

    def write(self, row, col, text, attribute=None):
        surface = self.surface
        top, left, _, _ = surface.work_area
        local_row, local_col = row + top, col + left
        if not (0 <= local_row < len(surface.rows) and 0 <= local_col < len(surface.rows[0])):
            raise ValueError(f"Screen position out of range: {row}, {col}")
        width = self.column_count if col < self.column_count else len(surface.rows[0]) - left
        text = text[:width - col]
        if not text:
            self.cursor(row, col)
            return
        attribute = self.standard if attribute is None else attribute
        self.write_surface_cells(local_row, local_col, text, attribute)
        self.last_row = row if self.last_row is None else max(row, self.last_row)
        self.row, self.col = row, min(col + len(text), self.column_count - 1)
        if self.video.track_cursor(self) or (self.windows and not self.active_window):
            self.render_screen()
            return
        physical_row, physical_col = local_row + surface.top, local_col + surface.left
        if self.active_window:
            board_top, board_left, board_bottom, board_right = self.board
            if not board_top <= physical_row <= board_bottom or physical_col > board_right:
                return
            start = max(0, board_left - physical_col)
            text = text[start:board_right - physical_col + 1]
            physical_col += start
        if text:
            if self.video.writing != self.video.visible or self.video.redirected:
                return
            origin_row, origin_col = self.video.origin
            height, width = self.video.grid
            y, x = physical_row - origin_row, physical_col - origin_col
            if 0 <= y < height and x < width and x + len(text) > 0:
                self.render_text(y, max(0, x), text[max(0, -x):width - x], attribute)

    def write_surface_cells(self, row, col, text, attribute):
        if self.active_window or not self.windows:
            self.write_cells(self.surface, row, col, text, attribute)
            return
        for position, char in enumerate(text, col):
            target = self.visible_surface(row, position)
            self.write_cells(target, row - target.top, position - target.left, char, attribute)

    @staticmethod
    def write_cells(surface, row, col, text, attribute):
        line = surface.rows[row]
        end = col + len(text)
        surface.rows[row] = line[:col] + text + line[end:]
        surface.attributes[row][col:end] = bytes((attribute,)) * len(text)

    def visible_surface(self, row, col):
        top, left, bottom, right = self.board
        if top <= row <= bottom and left <= col <= right:
            for surface in reversed(self.windows.values()):
                top, left, bottom, right = surface.bounds
                if top <= row <= bottom and left <= col <= right:
                    return surface
        return self.base

    @property
    def surface(self):
        return self.windows[self.active_window] if self.active_window else self.base

    @property
    def physical_mode(self):
        if self.active_window:
            return len(self.base.rows), len(self.base.rows[0])
        return self.row_count, self.column_count

    @property
    def physical_cursor(self):
        surface = self.surface
        top, left, _, _ = surface.work_area
        return self.row + surface.top + top, self.col + surface.left + left

    @property
    def board(self):
        if self.window_board is not None:
            return self.window_board
        rows, columns = self.physical_mode
        return 0, 0, rows - 1, columns - 1

    def composed_screen(self):
        if self.tools_keyboard.indicators and monotonic() >= self.key_indicator_update:
            self.update_key_indicators(repaint=False)
        if not self.windows:
            return self.compose_clock(self.rows, self.attributes)
        rows = self.base.rows.copy()
        attributes = [row.copy() for row in self.base.attributes]
        board_top, board_left, board_bottom, board_right = self.board
        shadow_width = 2 if self.physical_mode[0] < 40 else 1
        for surface in self.windows.values():
            top, left, bottom, right = surface.bounds
            if surface.shadow >= 0:
                shadow = bytes((surface.shadow & 255,))
                shadow_left = max(board_left, right + 1)
                shadow_end = min(board_right + 1, right + shadow_width + 1)
                if shadow_left < shadow_end:
                    for row in range(max(top + 1, board_top), min(bottom, board_bottom) + 1):
                        attributes[row][shadow_left:shadow_end] = shadow * (shadow_end - shadow_left)
                shadow_left = max(board_left, left + shadow_width)
                if board_top <= bottom + 1 <= board_bottom and shadow_left < shadow_end:
                    attributes[bottom + 1][shadow_left:shadow_end] = shadow * (shadow_end - shadow_left)
            start = max(board_left, left)
            end = min(board_right, right) + 1
            if start < end:
                cells = slice(start - left, end - left)
                for row in range(max(board_top, top), min(board_bottom, bottom) + 1):
                    text = surface.rows[row - top][cells]
                    rows[row] = rows[row][:start] + text + rows[row][end:]
                    attributes[row][start:end] = surface.attributes[row - top][cells]
        return self.compose_clock(rows, attributes)

    def redraw_screen(self):
        if self.video.redirected or self.video.writing != self.video.visible:
            return
        if not self.windows:
            self.render_clear()
            return
        self.render_screen()

    def select_window(self, number):
        if number != 0 and number not in self.windows:
            return -1
        current = self.surface
        current.cursor = self.row, self.col
        current.last_row = self.last_row
        return self.activate_window(number)

    def activate_window(self, number):
        self.active_window = number
        if number:
            self.windows[number] = self.windows.pop(number)
        surface = self.surface
        self.rows, self.attributes = surface.rows, surface.attributes
        self.update_window_size()
        self.row, self.col = surface.cursor
        self.last_row = surface.last_row
        self.render_screen()
        return number

    def render_screen(self):
        if self.display_depth:
            return
        if self.display:
            rows, attributes = self.video.visible_cells(self)
            for row, (text, colors) in enumerate(zip(rows, attributes)):
                for attribute, cells in groupby(enumerate(colors), key=itemgetter(1)):
                    columns = [col for col, _ in cells]
                    self.render_text(row, columns[0], text[columns[0]:columns[-1] + 1], attribute)
        self.render_cursor()

    def open_window(self, top, left, bottom, right, clear):
        board_top, board_left, board_bottom, board_right = self.board
        height = min(bottom - top + 1, board_bottom - board_top + 1)
        width = min(right - left + 1, board_right - board_left + 1)
        if height < 1 or width < 1 or len(self.windows) == 255:
            return -1
        top, left = self.window_position(top, left, height, width, self.window_mode)
        bottom = top + height - 1
        right = left + width - 1
        number = next(index for index in range(1, 256) if index not in self.windows)
        screen, colors = self.composed_screen()
        char = bytes((self.clear_character,)).decode("cp437")
        content = [char * width for _ in range(height)]
        attrs = [bytearray([self.standard]) * width for _ in content]
        if not clear and self.window_shadow == -1:
            first_col = max(left, board_left)
            last_col = min(right, board_right)
            if first_col <= last_col:
                start, end = first_col - left, last_col - left + 1
                for row in range(max(top, board_top), min(bottom, board_bottom) + 1):
                    line = content[row - top]
                    content[row - top] = line[:start] + screen[row][first_col:last_col + 1] + line[end:]
                    attrs[row - top][start:end] = colors[row][first_col:last_col + 1]
        self.windows[number] = TextSurface(top, left, content, attrs, shadow=self.window_shadow)
        return self.select_window(number)

    def update_window_size(self):
        top, left, bottom, right = self.surface.work_area
        self.row_count, self.column_count = bottom - top + 1, right - left + 1

    def set_window_board(self, bounds):
        if self.windows:
            return -1
        if bounds is not None:
            rows, columns = self.physical_mode
            top, left, bottom, right = bounds
            if not (0 <= top <= bottom < rows and 0 <= left <= right < columns):
                return -1
        self.window_board = bounds
        return 0

    def window_position(self, row, col, height, width, mode):
        top, left, bottom, right = self.board
        over_top, over_left, over_bottom, over_right = mode
        low_row = top - height if over_top else top
        high_row = bottom + 1 if over_bottom else bottom - height + 1
        low_col = left - width if over_left else left
        high_col = right + 1 if over_right else right - width + 1
        return min(max(row, low_row), high_row), min(max(col, low_col), high_col)

    def set_window_motion(self, enabled=None):
        previous = self.window_move_enabled
        if type(enabled) is bool:
            self.window_move_enabled = enabled
            if not enabled:
                self.move_origin = None
        return previous

    def set_scroll_lock(self, enabled=None):
        previous = self.scroll_lock
        if type(enabled) is bool:
            self.tools_keyboard.lock(16, enabled)
            self.update_key_indicators()
            self.scroll_lock = enabled
            if not enabled:
                self.move_origin = None
        return previous

    def window_key(self, key):
        if key == "scroll-lock":
            self.set_scroll_lock(not self.scroll_lock)
            return True
        if not (self.scroll_lock and self.window_move_enabled and self.active_window):
            self.move_origin = None
            return False
        row, col = self.surface.top, self.surface.left
        if self.move_origin is None or self.move_origin[0] is not self.surface:
            self.move_origin = (self.surface, row, col)
        vertical, horizontal = self.window_steps
        if key in WINDOW_DIRECTIONS:
            dy, dx = WINDOW_DIRECTIONS[key]
            self.move_window(row + dy * vertical, col + dx * horizontal)
        elif key == "esc":
            self.move_window(*self.move_origin[1:])
        elif key == "keypad-plus":
            self.center_window()
        return True

    def move_window(self, row, col, *, keep_visible=False):
        if not self.active_window:
            return -1
        surface = self.surface
        mode = (False, False, False, False) if keep_visible else self.window_mode
        surface.top, surface.left = self.window_position(row, col, len(surface.rows), len(surface.rows[0]), mode)
        self.render_screen()
        return self.active_window

    def center_window(self, center=False):
        surface = self.surface
        row, col = surface.top, surface.left
        if center is True:
            top, left, bottom, right = self.board
            row = (top + bottom + 1 - len(surface.rows)) // 2
            col = (left + right + 1 - len(surface.rows[0])) // 2
        return self.move_window(row, col, keep_visible=True)

    def window_bounds(self, keep_visible=False):
        surface = self.surface
        top, left, bottom, right = surface.bounds
        if self.active_window and keep_visible is True:
            height, width = bottom - top + 1, right - left + 1
            top, left = self.window_position(top, left, height, width, (False, False, False, False))
            bottom, right = top + height - 1, left + width - 1
        return top, left, bottom, right

    def format_window(self, adjustments=None):
        if not self.active_window:
            return -1
        surface = self.surface
        margins = (0, 0, 0, 0)
        if adjustments is not None:
            margins = tuple(max(0, old + change) for old, change in zip(surface.margins, adjustments))
        top, left, bottom, right = margins
        if top + bottom >= len(surface.rows) or left + right >= len(surface.rows[0]):
            return -1
        surface.margins = margins
        self.update_window_size()
        self.render_cursor()
        return self.active_window

    def box_window(self, frame, fill=None):
        if min(self.row_count, self.column_count) < 3:
            return -1
        top, left, bottom, right = self.surface.work_area
        if fill is not None and self.box_grow_delay > 0:
            row_steps = (bottom - top - 2) // 2
            col_steps = (right - left - 2) // 2
            for remaining in range(max(row_steps, col_steps), 0, -1):
                vertical = min(remaining, row_steps)
                horizontal = min(remaining, col_steps)
                self.draw_box(top + vertical, left + horizontal, bottom - vertical, right - horizontal, frame, fill)
                self.render_screen()
                self.pause(self.box_grow_delay if self.box_grow_delay > 1 else 0)
        self.draw_box(top, left, bottom, right, frame, fill)
        self.row = self.col = 0
        if self.active_window:
            self.format_window((1, 1, 1, 1))
        self.render_screen()
        return self.active_window

    def clear_rectangle(self, top, left, bottom, right):
        start = max(0, left)
        end = min(self.column_count, right + 1)
        if start < end:
            for row in range(max(0, top), min(self.row_count, bottom + 1)):
                self.write(row, start, " " * (end - start))

    def scroll_rectangle(self, top, left, bottom, right, vertical=0, horizontal=0):
        top, left = max(top, 0), max(left, 0)
        bottom, right = min(bottom, self.row_count - 1), min(right, self.column_count - 1)
        if top > bottom or left > right:
            return
        if (vertical or horizontal) and self.graphics is not None and self.graphics.driver is not None:
            if not self.graphics.driver.buffered:
                return
            self.graphics.driver.scrolls += 1
        saved = self.save(top, left, bottom, right)
        width, height = right - left + 1, bottom - top + 1
        blank = (" ", self.standard)
        rows = [
            list(zip(saved[i:i + width * 2:2], saved[i + 1:i + width * 2:2].encode("cp437")))
            for i in range(0, len(saved), width * 2)
        ]
        for row in range(height):
            source_row = row + vertical
            cells = [(rows[source_row][col + horizontal]
                      if 0 <= source_row < height and 0 <= col + horizontal < width and (vertical or horizontal)
                      else blank) for col in range(width)]
            self.paint_cells(cells, top + row, left)

    def box_rectangle(self, top, left, bottom, right, frame, fill, attribute):
        screen_top, screen_left, _, _ = self.surface.work_area
        upper, lower = sorted((top + screen_top, bottom + screen_top))
        start, end = sorted((left + screen_left, right + screen_left))
        self.draw_box(upper, start, lower, end, frame, fill, attribute)
        self.row, self.col = top + 1, left + 1
        self.render_screen()

    def draw_box(self, top, left, bottom, right, frame, fill, attribute=None):
        screen_top, screen_left, screen_bottom, screen_right = self.surface.work_area
        attribute = self.standard if attribute is None else attribute
        tl, horizontal_top, tr, vertical_right, br, horizontal_bottom, bl, vertical_left = frame

        def draw_run(row, first, last, char):
            first, last = max(first, screen_left), min(last, screen_right)
            if first <= last:
                self.write_surface_cells(row, first, char * (last - first + 1), attribute)

        for row in range(max(top, screen_top), min(bottom, screen_bottom) + 1):
            if top == bottom:
                draw_run(row, left, right, horizontal_top)
            elif left == right:
                draw_run(row, left, right, vertical_right)
            elif row == top:
                draw_run(row, left, left, tl)
                draw_run(row, left + 1, right - 1, horizontal_top)
                draw_run(row, right, right, tr)
            elif row == bottom:
                draw_run(row, left, left, bl)
                draw_run(row, left + 1, right - 1, horizontal_bottom)
                draw_run(row, right, right, br)
            else:
                draw_run(row, left, left, vertical_left)
                if fill is not None:
                    draw_run(row, left + 1, right - 1, fill)
                draw_run(row, right, right, vertical_right)

    def close_window(self):
        if not self.active_window:
            return -1
        number = self.active_window
        next_window = next((index for index in reversed(self.windows) if index != number), 0)
        del self.windows[number]
        return self.activate_window(next_window)

    def close_all_windows(self):
        if not self.windows:
            return -1
        if not self.active_window:
            self.base.cursor = self.row, self.col
            self.base.last_row = self.last_row
        self.windows.clear()
        return self.activate_window(0)

    def pause(self, milliseconds):
        if milliseconds > 0:
            sleep(milliseconds / 1000)

    def render_text(self, row, col, text, attribute):
        if self.display and not self.display_depth:
            self.emit(f"\x1b[{row + 1};{col + 1}H")
            visible = "".join(char if char.isprintable() else " " for char in text)
            if self.video.custom_palette:
                palette = self.video.palette()
                def rgb(index):
                    color = bytes.fromhex(palette[index][1:])
                    return ";".join(str(component) for component in color)
                background = rgb(background_index(attribute, self.blink_enabled))
                blink = ";5" if self.blink_enabled and attribute & 128 else ""
                self.emit(f"\x1b[38;2;{rgb(attribute & 15)};48;2;{background}{blink}m{visible}\x1b[0m")
            elif attribute == REVERSE:
                self.emit(f"\x1b[7m{visible}\x1b[0m")
            elif attribute == NORMAL:
                self.emit(visible)
            else:
                self.emit(ansi_color(attribute, self.blink_enabled) + visible + "\x1b[0m")

    def next_line(self, line_feed=True):
        if line_feed and self.video.lines > 0:
            self.video.line_count += 1
            if self.video.line_count >= self.video.lines:
                self.video.line_count = 0
                with self.keys() as keys:
                    next(keys, None)
        if self.row == self.row_count - 1:
            driver = self.graphics.driver if self.graphics is not None else None
            if driver is not None:
                if not driver.buffered:
                    self.cursor(self.row, 0)
                    return
                driver.scrolls += 1
            if self.active_window:
                surface = self.surface
                top, left, bottom, right = surface.work_area
                cells = slice(left, right + 1)
                for row in range(top, bottom):
                    line = surface.rows[row]
                    surface.rows[row] = line[:left] + surface.rows[row + 1][cells] + line[right + 1:]
                    surface.attributes[row][cells] = surface.attributes[row + 1][cells]
                self.write_cells(surface, bottom, left, " " * self.column_count, self.standard)
            else:
                self.rows.pop(0)
                self.rows.append(" " * self.column_count)
                self.attributes.pop(0)
                self.attributes.append(bytearray([self.standard]) * self.column_count)
            if self.last_row is not None:
                self.last_row = max(0, self.last_row - 1)
            if self.windows or driver is not None:
                self.redraw_screen()
            elif not self.video.redirected and self.video.writing == self.video.visible:
                if self.video.grid == self.physical_mode:
                    self.emit(ansi_color(self.standard) + "\x1b[1S\x1b[0m")
                else:
                    self.render_screen()
            self.cursor(self.row, 0)
        else:
            self.cursor(self.row + 1, 0)

    def output(self, text):
        offset = 0
        while offset < len(text):
            char = text[offset]
            if char == "\t" and self.video.tabs:
                fill = self.video.tab_fill(self.col)
                if fill:
                    self.write(self.row, self.col, fill)
                offset += 1
            elif char == "\r":
                self.cursor(self.row, 0)
                offset += 1
            elif char == "\n":
                self.next_line()
                offset += 1
            else:
                column = min(self.col, self.column_count - 1)
                width = self.column_count - column
                end = offset
                controls = "\r\n\t" if self.video.tabs else "\r\n"
                while end < min(len(text), offset + width) and text[end] not in controls:
                    end += 1
                self.write(self.row, column, text[offset:end])
                if end - offset == width:
                    self.next_line(line_feed=False)
                offset = end

    def set_bell(self, frequency=880, duration=30):
        if type(frequency) is int and type(duration) is int and 21 <= frequency <= 65535 and 1 <= duration <= 65535:
            self.bell_settings = (frequency, duration)
        return ""

    def bell(self):
        if sys.stdout.isatty():
            if os.name == "nt":
                import winsound
                frequency, duration = self.bell_settings
                if 37 <= frequency <= 32767:
                    try:
                        winsound.Beep(frequency, duration * 10)
                        return
                    except RuntimeError:
                        pass
            sys.stdout.write("\a")
            sys.stdout.flush()

    def save(self, top, left, bottom, right):
        if not (0 <= top <= bottom < self.row_count and 0 <= left <= right < self.column_count):
            raise ValueError("Invalid SAVESCREEN rectangle")
        rows, attributes = self.readable_screen()
        return "".join(
            rows[row][col] + bytes((attributes[row][col],)).decode("cp437")
            for row in range(top, bottom + 1) for col in range(left, right + 1)
        )

    def capture_screen(self, top, left, bottom, right):
        snapshot = self.save(top, left, bottom, right)
        self.saved_cursor = self.row, self.col
        return snapshot

    def restore_screen(self, top, left, bottom, right, snapshot):
        if not (0 <= top <= bottom < self.row_count and 0 <= left <= right < self.column_count):
            raise ValueError("Invalid RESTSCREEN rectangle")
        width = right - left + 1
        if not isinstance(snapshot, str) or len(snapshot) != 2 * width * (bottom - top + 1):
            raise ValueError("RESTSCREEN requires a SAVESCREEN buffer matching its rectangle")
        last_row = self.last_row
        for row in range(top, bottom + 1):
            start = 2 * width * (row - top)
            data = snapshot[start:start + 2 * width]
            self.paint_cells(zip(data[::2], data[1::2].encode("cp437")), row, left)
        self.last_row = last_row
        self.cursor(*self.saved_cursor)

    def cell_span(self, row=None, col=None, count=None):
        row = self.row if row is None else int(row)
        col = self.col if col is None else int(col)
        if not 0 <= row < self.row_count or not 0 <= col < self.column_count:
            raise ValueError(f"Screen position out of range: {row}, {col}")
        start = row * self.column_count + col
        end = self.row_count * self.column_count
        if count is not None:
            end = min(end, start + max(0, int(count)))
        return range(start, end)

    def readable_screen(self):
        if not self.active_window:
            return self.composed_screen()
        top, left, bottom, right = self.surface.work_area
        if not any(self.surface.margins):
            return self.rows, self.attributes
        return ([row[left:right + 1] for row in self.rows[top:bottom + 1]],
                [row[left:right + 1] for row in self.attributes[top:bottom + 1]])

    def screen_cells(self, row=None, col=None, count=None):
        rows, attributes = self.readable_screen()
        for offset in self.cell_span(row, col, count):
            line, column = divmod(offset, self.column_count)
            yield rows[line][column], attributes[line][column]

    def paint_cells(self, cells, row=None, col=None):
        span = self.cell_span(row, col)
        position = span.start
        cursor = self.row, self.col
        for attribute, group in groupby(islice(cells, len(span)), key=itemgetter(1)):
            text = "".join(char for char, _ in group)
            while text:
                line, column = divmod(position, self.column_count)
                width = self.column_count - column
                self.write(line, column, text[:width], attribute)
                position += min(len(text), width)
                text = text[width:]
        if position != span.start:
            self.cursor(*cursor)
        return ""

    def close(self):
        self.display_depth = 0
        self.input_mode.close()
        if not self.cursor_style:
            self.emit("\x1b[?25h")
        if self.last_row is not None:
            self.cursor(min(self.last_row + 1, self.row_count - 1), 0)
        if self.windows_mode is not None:
            import ctypes

            handle, previous = self.windows_mode
            ctypes.windll.kernel32.SetConsoleMode(handle, previous)
            self.windows_mode = None

    def text_pointer_visibility(self, visible):
        pass

    def poll_text_pointer(self):
        pass

    def events(self):
        if self.key_reader is None:
            self.key_reader = self.read_events(self.buffered_keys())
        return self.key_reader

    def physical_keys(self):
        if self.physical_reader is None:
            self.physical_reader = iter(self.input_mode.enter_context(self.keys()))
        return self.physical_reader

    def poll_event(self):
        self.pump_bios()
        while self.injected_keys:
            event = next(self.read_events((self.injected_keys.popleft(),)), None)
            if event is not None:
                return event
        return self.poll_unbuffered_event()

    def poll_unbuffered_event(self, *, update_last=True):
        keys = self.physical_keys()
        while self.key_available():
            raw = next(keys, None)
            if raw is None:
                break
            event = next(self.read_events((raw,), update_last=update_last), None)
            if event is not None:
                return event
        return None

    def peek_event(self):
        if not self.typeahead:
            return None
        self.pump_bios()
        if not self.injected_keys:
            event = self.poll_unbuffered_event(update_last=False)
            if event is not None:
                key, _ = event
                self.injected_keys.append(key if isinstance(key, GraphicsPointer) else event)
        if self.injected_keys:
            event = self.injected_keys[0]
            return (event, 0) if isinstance(event, GraphicsPointer) else event
        return None

    def key_available(self):
        if self.pending:
            return True
        if os.name == "nt":
            from msvcrt import kbhit

            return sys.stdin.isatty() and kbhit()
        from select import select

        return bool(select([sys.stdin], [], [], 0)[0])

    def keyboard(self, text):
        self.injected_keys.clear()
        if not self.typeahead:
            return
        for char in text:
            byte = char.encode("cp437")
            key = CONTROL_KEYS.get(byte, char)
            self.injected_keys.append((key, KEY_CODES.get(key, byte[0])))

    def scan_code(self, key, code):
        if len(key) == 1:
            scan = ASCII_SCANS.get(key.lower(), 0)
        elif key.startswith("ctrl-") and len(key) == 6:
            scan = ALT_LETTER_SCANS.get(key[-1], 0)
        else:
            scan = SPECIAL_SCANS.get(key, 0)
        low = code if len(key) == 1 or key in ASCII_CONTROLS or (key.startswith("ctrl-") and len(key) == 6) else 0
        return (scan << 8) | (low & 255)

    def decode_bios(self, scan):
        low, high = scan & 255, scan >> 8
        if low:
            byte = bytes((low,))
            return CONTROL_KEYS.get(byte, byte.decode("cp437")), low
        key = WINDOWS_KEYS.get(chr(high), "ignored")
        return key, KEY_CODES.get(key, 0)

    def set_typeahead(self, count=None):
        previous = self.typeahead
        if type(count) is int and count >= 0:
            self.typeahead = 0 if not count else max(50, min(count, 4096))
            self.injected_keys.clear()
        return previous

    def send_keys(self, packed=None, additive=False):
        if not isinstance(packed, str):
            packed = ""
        if additive is not True:
            self.injected_keys.clear()
        data = packed.encode("cp437")
        for low, high in zip(data[::2], data[1::2]):
            if len(self.injected_keys) >= self.typeahead:
                return False
            self.injected_keys.append(self.decode_bios(bios_word(low | (high << 8))))
        return True

    def pump_bios(self):
        keyboard = self.tools_keyboard
        while keyboard.bios:
            scan = keyboard.bios.popleft()
            if keyboard.dispatch("any", [scan]):
                keyboard.bios.clear()
                break
            mapped = keyboard.translation(scan)
            if mapped == -1:
                continue
            scan = (mapped or scan) & 65535
            keyboard.record(scan, self.typeahead)
            key, code = self.decode_bios(scan)
            if scan == 0x4e2b:
                key = "keypad-plus"
            if not self.window_key(key):
                self.injected_keys.append((key, code))

    def lock_state(self, mask, enabled=None):
        previous = self.tools_keyboard.lock(mask, enabled)
        if type(enabled) is bool:
            self.update_key_indicators()
        return previous

    def show_key(self, key=None, row=None, col=None, on=None, off=None, color=None, other=None):
        keyboard = self.tools_keyboard
        mask = {"C": 64, "N": 32, "I": 128, "S": 16}.get(str(key).upper())
        if key is None:
            keyboard.indicators.clear()
        elif mask is not None:
            keyboard.indicators.pop(mask, None)
            if isinstance(on, str) and isinstance(off, str) and len(on) == len(off):
                color = color_attribute(color) if isinstance(color, str) else 7 if color is None else int(color) & 255
                other = color_attribute(other) if isinstance(other, str) else color if other is None else int(other) & 255
                keyboard.indicators[mask] = (int(row or 0), int(col or 0), on[:15], off[:15], color, other)
                self.update_key_indicators()
        return ""

    def update_key_indicators(self, *, repaint=True):
        self.key_indicator_update = monotonic() + 0.2
        keyboard = self.tools_keyboard
        for mask, (row, col, on, off, color, other) in keyboard.indicators.items():
            if 0 <= row < len(self.base.rows) and 0 <= col < len(self.base.rows[row]):
                active = keyboard.status & mask
                self.write_cells(self.base, row, col, (on if active else off)[:len(self.base.rows[row]) - col],
                                 color if active else other)
        if keyboard.indicators and repaint:
            self.render_screen()

    def poll_physical_key(self, keys):
        return next(keys, None) if self.key_available() else None

    def buffered_keys(self):
        physical_keys = None
        keyboard = self.tools_keyboard
        while True:
            if keyboard.mode:
                keyboard.before_input("INPUTMODE", 0)
                keyboard.timers("INPUTMODE", 0)
            self.pump_bios()
            if self.injected_keys:
                yield self.injected_keys.popleft()
                continue
            if physical_keys is None:
                physical_keys = self.physical_keys()
            if self.clock is not None:
                self.render_screen()
            if keyboard.mode and (keyboard.interval or keyboard.alarm):
                key = self.poll_physical_key(physical_keys)
                if key is None:
                    sleep(0.005)
                    continue
            else:
                key = next(physical_keys, None)
                if key is None:
                    return
            yield key

    def read_events(self, keys, *, update_last=True):
        for key in keys:
            if isinstance(key, GraphicsPointer):
                yield key, 0
                continue
            virtual = isinstance(key, tuple)
            if virtual:
                key, code = key
            elif key in KEY_CODES:
                code = KEY_CODES[key]
            elif len(key) == 1 and (encoded := key.encode("cp437", errors="ignore")):
                code = encoded[0]
            else:
                continue
            if not virtual:
                keyboard = self.tools_keyboard
                if keyboard.disabled:
                    continue
                if key in ("caps-lock", "num-lock", "insert"):
                    mask = {"caps-lock": 64, "num-lock": 32, "insert": 128}[key]
                    self.lock_state(mask, not bool(keyboard.status & mask))
                    if key != "insert":
                        continue
                scan = self.scan_code(key, code)
                keyboard.keystroke()
                if keyboard.dispatch("any", [scan]):
                    continue
                mapped = keyboard.translation(scan)
                if mapped == -1:
                    continue
                if mapped:
                    scan = mapped & 65535
                    key, code = self.decode_bios(scan)
                keyboard.record(scan, self.typeahead)
                if self.window_key(key):
                    continue
            if update_last:
                self.last_key = code
            yield key, code

    @contextmanager
    def keys(self):
        if not sys.stdin.isatty():
            yield self.byte_keys(lambda count: os.read(sys.stdin.fileno(), count), lambda: self.key_available())
        elif os.name == "nt":
            yield self.windows_keys()
        else:
            import select
            import termios
            import tty

            fd = sys.stdin.fileno()
            previous = termios.tcgetattr(fd)
            tty.setcbreak(fd)

            def ready():
                return bool(select.select([fd], [], [], 0.05)[0])

            try:
                yield self.byte_keys(lambda size: os.read(fd, size), ready, meta_prefix=True)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, previous)

    def byte_keys(self, read, ready, *, meta_prefix=False):
        decoder = codecs.getincrementaldecoder(sys.stdin.encoding or "utf-8")(errors="replace")
        while byte := self.pending or read(1):
            self.pending = b""
            if byte == b"\x1b":
                prefix = read(1) if ready() else b""
                if meta_prefix and len(prefix) == 1 and b"a" <= prefix <= b"z":
                    yield f"alt-{prefix.decode('ascii')}"
                    continue
                if prefix not in (b"[", b"O"):
                    self.pending = prefix
                    yield "esc"
                    continue
                sequence = b""
                while ready() and (part := read(1)):
                    sequence += part
                    if 64 <= part[0] <= 126:
                        break
                yield ANSI_KEYS.get(sequence, "ignored")
            elif byte in CONTROL_KEYS:
                yield CONTROL_KEYS[byte]
            else:
                yield from decoder.decode(byte)

    @staticmethod
    def windows_keys():
        from ctypes import windll
        from msvcrt import getwch

        scroll_state = windll.user32.GetKeyState(0x91) & 1
        while True:
            char = getwch()
            current = windll.user32.GetKeyState(0x91) & 1
            if scroll_state != current:
                scroll_state = current
                yield "scroll-lock"
            if char in ("\x00", "\xe0"):
                yield WINDOWS_KEYS.get(getwch(), "ignored")
            else:
                yield CONTROL_KEYS.get(char.encode("utf-8"), char)
