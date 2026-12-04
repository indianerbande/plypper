"""Screen cells and color conversions from CA-Clipper Tools 3."""

from itertools import cycle, repeat

from .numeric import NUMERIC_TYPES
from .storage import data_path
from .tool_video import VIDEO_FUNCTIONS
from .terminal import COLOR_ALIASES, COLOR_NAMES


SCREEN_FILE_BYTES = 4000


def color_to_number(value=None):
    if type(value) in NUMERIC_TYPES:
        return value
    if not isinstance(value, str):
        return 0
    content = "".join(value.upper().split())
    flags = (8 if "+" in content else 0) | (128 if "*" in content else 0)
    foreground, _, background = content.replace("+", "").replace("*", "").partition("/")

    def component(text):
        if text.isascii() and text.isdecimal():
            return int(text)
        return COLOR_NAMES.index(COLOR_ALIASES.get(text, text or "N"))

    try:
        foreground, background = component(foreground), component(background)
    except ValueError:
        return 0
    return flags | foreground | (background << 4) if foreground <= 15 and background <= 15 else 0


def number_to_color(number=0, symbolic=False):
    number = int(number) & 255
    if not symbolic:
        return f"{number & 15:02d}/{number >> 4:02d}"
    foreground = COLOR_NAMES[number & 7].ljust(2)
    background = COLOR_NAMES[(number >> 4) & 7].ljust(2)
    return foreground + ("+" if number & 8 else " ") + "/" + background + ("*" if number & 128 else " ")


def screen_attribute(terminal, row=None, col=None):
    return next(terminal.screen_cells(row, col, 1))[1]


def screen_string(terminal, row=None, col=None, count=None):
    return "".join(char + bytes((attribute,)).decode("cp437")
                   for char, attribute in terminal.screen_cells(row, col, count))


def string_screen(terminal, text="", row=None, col=None):
    return terminal.paint_cells(zip(text[::2], text[1::2].encode("cp437")), row, col)


def screen_mix(terminal, text="", attributes="", row=None, col=None):
    return terminal.paint_cells(zip(text, cycle(attributes.encode("cp437"))), row, col)


def say_screen(terminal, text="", row=None, col=None):
    attributes = (attribute for _, attribute in terminal.screen_cells(row, col, len(text)))
    return terminal.paint_cells(zip(text, attributes), row, col)


def character_number(value, default):
    if type(value) in NUMERIC_TYPES:
        return int(value) & 255
    if isinstance(value, str) and value:
        return value[0].encode("cp437")[0]
    return default


def set_clear_attribute(terminal, value=None):
    terminal.clear_attribute = 7 if value is None else int(color_to_number(value)) & 255
    return ""


def set_clear_character(terminal, value=None):
    terminal.clear_character = character_number(value, 255)
    return ""


def clear_eol(terminal, row=None, col=None, *, fixed=False):
    row = terminal.row if row is None else row
    if fixed:
        return clear_window(terminal, row, col, row, None, 7, 255)
    return clear_window(terminal, row, col, row)


def rectangle(terminal, top, left, bottom, right):
    top = terminal.row if top is None else int(top)
    left = terminal.col if left is None else int(left)
    bottom = terminal.row_count - 1 if bottom is None else int(bottom)
    right = terminal.column_count - 1 if right is None else int(right)
    if 0 <= top <= bottom < terminal.row_count and 0 <= left <= right < terminal.column_count:
        return top, left, bottom, right
    return None


def map_screen(terminal, top, left, bottom, right, transform):
    area = rectangle(terminal, top, left, bottom, right)
    if area is not None:
        top, left, bottom, right = area
        for row in range(top, bottom + 1):
            cells = terminal.screen_cells(row, left, right - left + 1)
            terminal.paint_cells((transform(char, attr) for char, attr in cells), row, left)
    return ""


def clear_window(terminal, top=None, left=None, bottom=None, right=None, attr=None, char=None):
    attribute = terminal.clear_attribute if attr is None else int(color_to_number(attr)) & 255
    fill = bytes((character_number(char, terminal.clear_character),)).decode("cp437")
    return map_screen(terminal, top, left, bottom, right, lambda _, __: (fill, attribute))


def char_window(terminal, top=None, left=None, bottom=None, right=None, new=None, old=None):
    replacement = bytes((character_number(new, terminal.clear_character),)).decode("cp437")
    selected = None if old is None else bytes((character_number(old, 0),)).decode("cp437")
    return map_screen(terminal, top, left, bottom, right, lambda char, attr: (
        replacement if selected in (None, char) else char, attr
    ))


def untext_window(terminal, top=None, left=None, bottom=None, right=None, new=None, low=None, high=None):
    fill = bytes((character_number(new, terminal.clear_character),)).decode("cp437")
    first, last = character_number(low, 176), character_number(high, 223)

    def replace(char, attr):
        code = char.encode("cp437")[0]
        keep = first <= code <= last if first <= last else code >= first or code <= last
        return (char if keep else fill), attr

    return map_screen(terminal, top, left, bottom, right, replace)


def clear_slow(terminal, delay=None, top=0, left=0, bottom=None, right=None, char=None):
    area = rectangle(terminal, top, left, bottom, right)
    if area is None:
        return ""
    top, left, bottom, right = area
    fill = bytes((character_number(char, terminal.clear_character),)).decode("cp437")
    delay = effect_delay(delay)
    while top <= bottom and left <= right:
        for row in (top,) if top == bottom else (top, bottom):
            terminal.paint_cells(repeat((fill, terminal.standard), right - left + 1), row, left)
        for row in range(top + 1, bottom):
            terminal.paint_cells(((fill, terminal.standard),), row, left)
            if left < right:
                terminal.paint_cells(((fill, terminal.standard),), row, right)
        terminal.pause(delay)
        top, left, bottom, right = top + 1, left + 1, bottom - 1, right - 1
    return ""


def screen_mark(terminal, text=None, attr=None, match_case=False, mark_all=False, before="", after=""):
    if not isinstance(text, str) or not text:
        return False
    text = text.encode("cp437")
    needle = text if match_case is True else text.upper()
    preceding = before.encode("cp437") if isinstance(before, str) else b""
    trailing = after.encode("cp437") if isinstance(after, str) else b""
    attribute = terminal.clear_attribute if attr is None else int(color_to_number(attr)) & 255
    found = False
    for row, original in enumerate(terminal.readable_screen()[0]):
        screen = original.encode("cp437")
        haystack = screen if match_case is True else screen.upper()
        start = 0
        while (col := haystack.find(needle, start)) != -1:
            end = col + len(needle)
            if ((not preceding or not col or screen[col - 1] in preceding)
                    and (not trailing or end == len(screen) or screen[end] in trailing)):
                terminal.paint_cells(((char, attribute) for char in original[col:end]), row, col)
                found = True
                if mark_all is not True:
                    return True
                start = end
            else:
                start = col + 1
    return found


def color_window(terminal, top=None, left=None, bottom=None, right=None, new=None, old=None):
    new_attr = terminal.clear_attribute if new is None else int(color_to_number(new)) & 255
    old_attr = None if old is None else int(color_to_number(old)) & 255
    return map_screen(terminal, top, left, bottom, right,
                      lambda char, attr: (char, new_attr if old_attr in (None, attr) else attr))


def invert_attribute(value=None):
    attr = int(color_to_number(value))
    return (attr & 0x88) | ((attr & 0x07) << 4) | ((attr & 0x70) >> 4)


def invert_window(terminal, top=None, left=None, bottom=None, right=None):
    return map_screen(terminal, top, left, bottom, right,
                      lambda char, attr: (char, invert_attribute(attr)))


def effect_position(terminal, row, col):
    row = int(row) if type(row) in NUMERIC_TYPES else terminal.row
    col = int(col) if type(col) in NUMERIC_TYPES else terminal.col
    return row, col


def effect_delay(delay):
    return max(0, int(delay)) if type(delay) in NUMERIC_TYPES else 4


def say_down(terminal, text=None, delay=None, row=None, col=None):
    row, col = effect_position(terminal, row, col)
    if not isinstance(text, str) or not (0 <= row < terminal.row_count and 0 <= col < terminal.column_count):
        return ""
    delay = effect_delay(delay)
    for index, char in enumerate(text[:terminal.row_count - row]):
        terminal.paint_cells(((char, terminal.standard),), row + index, col)
        terminal.pause(delay)
    return ""


def say_spread(terminal, text=None, delay=None, row=None, col=None):
    center = col if type(col) in NUMERIC_TYPES else (terminal.column_count - 1) // 2
    row, center = effect_position(terminal, row, center)
    if not isinstance(text, str) or not (0 <= row < terminal.row_count and 0 <= center < terminal.column_count):
        return ""
    delay = effect_delay(delay)
    left_span = (len(text) - 1) // 2
    for span in range(min(left_span, center) + 1):
        start = center - span
        fragment = text[left_span - span:len(text) - left_span + span]
        fragment = fragment[:terminal.column_count - start]
        terminal.paint_cells(((char, terminal.standard) for char in fragment), row, start)
        terminal.pause(delay)
    return ""


def say_move_in(terminal, text=None, delay=None, row=None, col=None, from_right=False):
    row, col = effect_position(terminal, row, col)
    if not isinstance(text, str) or not text or not (0 <= row < terminal.row_count and 0 <= col < terminal.column_count):
        return ""
    delay = effect_delay(delay)
    width = terminal.column_count - col
    for length in range(1, len(text) + 1):
        if from_right is True:
            end = min(width, len(text))
            start = max(0, end - length)
            fragment = text[:end - start]
        else:
            start = 0
            fragment = text[-length:][:width]
        terminal.paint_cells(((char, terminal.standard) for char in fragment), row, col + start)
        terminal.pause(delay)
    terminal.cursor(row, col + len(text))
    return ""


def color_replace(terminal, new=None, old=None):
    return color_window(terminal, 0, 0, None, None, new, old)


def screen_file(vm, name, overwrite=False, offset=None, trim=False):
    terminal = vm.terminal
    text = screen_string(terminal, 0, 0, SCREEN_FILE_BYTES // 2)
    return vm.file_copies.write_string(text, name, overwrite, offset if overwrite is True else None, trim)


def file_screen(terminal, name=None, offset=None):
    if not isinstance(name, str) or not name:
        return 0
    path = data_path(name.replace("\\", "/"), "")
    try:
        with path.open("rb") as stream:
            stream.seek(int(offset or 0))
            data = stream.read(SCREEN_FILE_BYTES)
    except OSError:
        return 0
    count = len(data)
    if count % 2:
        row, col = divmod(count // 2, terminal.column_count)
        data += bytes((screen_attribute(terminal, row, col),))
    string_screen(terminal, data.decode("cp437"), 0, 0)
    return count


def screen_size(terminal, physical=False):
    rows, columns = terminal.physical_mode if physical is True else (terminal.row_count, terminal.column_count)
    return rows * columns * 2


def open_window(terminal, top=None, left=None, bottom=None, right=None, clear=False):
    coordinates = top, left, bottom, right
    if any(type(value) not in NUMERIC_TYPES for value in coordinates):
        return -1
    return terminal.open_window(*map(int, coordinates), clear is True)


def select_window(terminal, number=None):
    if type(number) not in NUMERIC_TYPES:
        return terminal.active_window
    return terminal.select_window(int(number))


BOX_FRAMES = (
    bytes((201, 205, 187, 186, 188, 205, 200, 186)),
    bytes((218, 196, 191, 179, 217, 196, 192, 179)),
    bytes((213, 205, 184, 179, 190, 205, 212, 179)),
    bytes((214, 196, 183, 186, 189, 196, 211, 186)),
    bytes((219, 223, 219, 219, 219, 220, 219, 219)),
    bytes((222, 223, 221, 221, 221, 220, 222, 222)),
    bytes((222, 219, 221, 221, 221, 219, 222, 222)),
    bytes((219,)) * 8,
)


def display_box(terminal, top, left, bottom, right, value, color=None):
    if isinstance(value, str):
        frame = value[:8].ljust(8, value[-1:] or " ")
        fill = value[8:9] or (" " if not value else None)
    else:
        frame = BOX_FRAMES[0 if value == 2 else 1].decode("cp437")
        fill = None
    attribute = int(color_to_number(color.partition(",")[0])) & 255 if isinstance(color, str) else None
    terminal.box_rectangle(int(top), int(left), int(bottom), int(right), frame, fill, attribute)


def set_box_grow(terminal, delay=None):
    delay = int(delay) if type(delay) in NUMERIC_TYPES else 0
    terminal.box_grow_delay = ((delay + 32768) & 65535) - 32768
    return ""


def window_box(terminal, value=None, *_):
    if isinstance(value, str) and value:
        return terminal.box_window(value[:8].ljust(8, value[-1]), value[8:9] or None)
    style = int(value) & 15 if type(value) in NUMERIC_TYPES else 0
    frame = BOX_FRAMES[style & 3 | (style & 8) >> 1].decode("cp437")
    fill = bytes((terminal.clear_character,)).decode("cp437") if not style & 4 else None
    return terminal.box_window(frame, fill)


def window_format(terminal, *adjustments):
    if not adjustments or all(value is None for value in adjustments):
        return terminal.format_window()
    margins = tuple(int(value) if type(value) in NUMERIC_TYPES else 0 for value in adjustments[:4])
    return terminal.format_window(margins + (0,) * (4 - len(margins)))


def window_board(terminal, *coordinates):
    if not coordinates or all(value is None for value in coordinates):
        return terminal.set_window_board(None)
    if len(coordinates) != 4 or any(type(value) not in NUMERIC_TYPES for value in coordinates):
        return -1
    return terminal.set_window_board(tuple(map(int, coordinates)))


def window_mode(terminal, top=None, left=None, bottom=None, right=None):
    terminal.window_mode = tuple(new if type(new) is bool else old
                                 for new, old in zip((top, left, bottom, right), terminal.window_mode))
    return terminal.active_window


def window_shadow(terminal, value=None):
    previous = terminal.window_shadow
    if type(value) in NUMERIC_TYPES or isinstance(value, str):
        terminal.window_shadow = int(color_to_number(value))
    return previous


def window_move(terminal, top=None, left=None):
    if type(top) not in NUMERIC_TYPES or type(left) not in NUMERIC_TYPES:
        return -1
    return terminal.move_window(int(top), int(left))


def window_step(terminal, vertical=None, horizontal=None):
    if type(vertical) not in NUMERIC_TYPES or type(horizontal) not in NUMERIC_TYPES:
        return -1
    rows, columns = terminal.physical_mode
    dy, dx = int(vertical), int(horizontal)
    if not (0 <= dy < rows and 0 <= dx < columns):
        return -1
    terminal.window_steps = dy, dx
    return terminal.active_window


def formatted_coordinate(terminal, index, relative):
    if not terminal.active_window:
        return 0 if relative is True else terminal.board[index]
    margin = terminal.surface.margins[index]
    if relative is True:
        return margin
    return terminal.window_bounds()[index] + (margin if index < 2 else -margin)


SCREEN_FUNCTIONS = {
    **VIDEO_FUNCTIONS,
    "CLEOL": lambda t, row=None, col=None: clear_eol(t, row, col, fixed=True),
    "CLWIN": lambda t, top=None, left=None, bottom=None, right=None: clear_window(t, top, left, bottom, right, 7, 255),
    "UNTEXTWIN": untext_window,
    "SCREENSIZE": screen_size,
    "WSTEP": window_step,
    "WSETMOVE": lambda terminal, value=None: terminal.set_window_motion(value),
    "KSETSCROLL": lambda terminal, value=None: terminal.set_scroll_lock(value),
    "WOPEN": open_window, "WSELECT": select_window,
    "WCLOSE": lambda terminal: terminal.close_window(),
    "WACLOSE": lambda terminal: terminal.close_all_windows(),
    "WROW": lambda terminal, visible=False: terminal.window_bounds(visible)[0],
    "WCOL": lambda terminal, visible=False: terminal.window_bounds(visible)[1],
    "WLASTROW": lambda terminal, visible=False: terminal.window_bounds(visible)[2],
    "WLASTCOL": lambda terminal, visible=False: terminal.window_bounds(visible)[3],
    "WFROW": lambda terminal, relative=False: formatted_coordinate(terminal, 0, relative),
    "WFCOL": lambda terminal, relative=False: formatted_coordinate(terminal, 1, relative),
    "WFLASTROW": lambda terminal, relative=False: formatted_coordinate(terminal, 2, relative),
    "WFLASTCOL": lambda terminal, relative=False: formatted_coordinate(terminal, 3, relative),
    "WBOX": window_box, "WFORMAT": window_format, "WSETSHADOW": window_shadow,
    "SETBOXGROW": set_box_grow, "GETBOXGROW": lambda terminal: terminal.box_grow_delay,
    "WBOARD": window_board, "WMODE": window_mode, "WMOVE": window_move,
    "WCENTER": lambda terminal, center=False: terminal.center_window(center),
    "WNUM": lambda terminal: max(terminal.windows, default=0),
    "GETCLEARA": lambda terminal: terminal.clear_attribute,
    "GETCLEARB": lambda terminal: terminal.clear_character,
    "SETCLEARA": set_clear_attribute, "SETCLEARB": set_clear_character,
    "CLEARWIN": clear_window, "CHARWIN": char_window, "CLEARSLOW": clear_slow, "SCREENMARK": screen_mark,
    "COLORREPL": color_replace, "COLORWIN": color_window, "FILESCREEN": file_screen,
    "INVERTATTR": lambda terminal, value=None: invert_attribute(value), "INVERTWIN": invert_window,
    "NUMCOL": lambda terminal: terminal.column_count,
    "SAYDOWN": say_down, "SAYMOVEIN": say_move_in, "SAYSPREAD": say_spread,
    "SCREENATTR": screen_attribute, "SCREENSTR": screen_string, "STRSCREEN": string_screen,
    "SCREENMIX": screen_mix, "SAYSCREEN": say_screen, "CLEAREOL": clear_eol,
}
