"""CA-Clipper memo buffers and interactive text editing."""

from dataclasses import dataclass
import re

from .numeric import NUMERIC_TYPES


HARD_BREAK = "\r\n"
SOFT_BREAK = "\u00ec\n"  # OEM byte 141 followed by LF.
LINE_BREAK = re.compile(f"({HARD_BREAK}|{SOFT_BREAK})")
ME_IDLE, ME_UNKEY, ME_UNKEYX, ME_INIT = range(4)
ME_DATA, ME_TOGGLEWRAP, ME_TOGGLESCROLL = 33, 34, 35
ME_WORDRIGHT, ME_BOTTOMRIGHT = 100, 101
MEMO_KEYS = {1, 2, 3, 4, 5, 6, 7, 8, 9, 13, 18, 19, 20, 22, 23, 24, 25, 26, 27, 29, 30, 31}
CONFIGURABLE = {2, 20, 22, 23, 25, 27}


@dataclass
class MemoLine:
    text: str
    ending: str = ""


def split_lines(text):
    parts = iter(LINE_BREAK.split(text))
    return [MemoLine(part, next(parts, "")) for part in parts]


class MemoEditor:
    def __init__(self, form, original, rectangle, editable, line_length, tab_size, position, window):
        self.form = form
        self.screen = form.terminal
        self.original = original
        self.top, self.left, bottom, right = rectangle
        self.height, self.width = bottom - self.top + 1, right - self.left + 1
        self.line_length = line_length
        self.tab_size = tab_size
        self.editable = self.scroll = editable
        self.wrap = True
        self.changed = False
        self.lines = split_lines(original)
        self.row, self.col = position
        self.start_row = max(0, self.row - window[0])
        self.start_col = max(0, self.col - window[1])

    @property
    def text(self):
        return "".join(line.text + line.ending for line in self.lines)

    @property
    def line(self):
        return self.lines[self.row]

    def visual_column(self, text):
        return len(self.display_text(text))

    def character_index(self, text, column):
        visual = 0
        for index, char in enumerate(text):
            next_column = visual + (self.tab_size - visual % self.tab_size if char == "\t" else 1)
            if next_column > column:
                return index
            visual = next_column
        return len(text)

    def wrap_lines(self, text, ending, *, at_limit=False):
        lines = []
        limit = self.line_length if at_limit else self.line_length + 1
        while self.visual_column(text) > limit:
            boundary = max(1, self.character_index(text, self.line_length + 1))
            space = max(text.rfind(" ", 0, boundary), text.rfind("\t", 0, boundary))
            cut = space + 1 if space >= 0 else boundary
            lines.append(MemoLine(text[:cut], SOFT_BREAK))
            text = text[cut:]
        lines.append(MemoLine(text, ending))
        return lines

    def format_buffer(self):
        if self.wrap:
            self.lines = [
                line
                for paragraph in split_lines(self.original.replace(SOFT_BREAK, ""))
                for line in self.wrap_lines(paragraph.text, paragraph.ending)
            ]
        self.row = min(self.row, len(self.lines) - 1)
        self.col = min(self.col, self.line_length)

    def format_paragraph(self, *, at_limit=False):
        end = self.row
        while end + 1 < len(self.lines) and self.lines[end].ending == SOFT_BREAK:
            end += 1
        text = "".join(line.text for line in self.lines[self.row:end + 1])
        position = self.character_index(self.line.text, self.col)
        if position == len(self.line.text):
            position += max(0, self.col - self.visual_column(self.line.text))
        lines = self.wrap_lines(text, self.lines[end].ending, at_limit=at_limit)
        self.lines[self.row:end + 1] = lines
        for line in lines[:-1]:
            if position < len(line.text):
                break
            position -= len(line.text)
            self.row += 1
        self.col = self.visual_column(self.line.text[:position]) + max(0, position - len(self.line.text))

    def paint(self):
        self.row = max(0, min(self.row, len(self.lines) - 1))
        if self.scroll:
            self.start_row = max(0, min(self.start_row, self.row))
            self.start_row = max(self.start_row, self.row - self.height + 1)
        else:
            self.start_row = self.row
        if self.start_col > self.col:
            self.start_col = self.col
        if self.col >= self.start_col + self.width:
            self.start_col = self.col - max(0, self.width - 2)
        for offset in range(self.height):
            index = self.start_row + offset
            text = self.lines[index].text if index < len(self.lines) else ""
            text = self.display_text(text)[self.start_col:self.start_col + self.width]
            self.screen.write(self.top + offset, self.left, text.ljust(self.width))
        self.screen.cursor(self.top + self.row - self.start_row, self.left + self.col - self.start_col)

    def display_text(self, text):
        # Only CRLF ends a line. A bare CR occupies a blank cell.
        if "\r" not in text and "\n" not in text:
            return text.expandtabs(self.tab_size)
        expanded, column = [], 0
        for char in text:
            if char == "\t":
                count = self.tab_size - column % self.tab_size
                expanded.append(" " * count)
                column += count
            else:
                expanded.append(" " if char == "\r" else char)
                column += 1
        return "".join(expanded)

    def word_move(self, direction):
        index = self.character_index(self.line.text, self.col)
        text = self.line.text
        if direction < 0:
            if index == 0 and self.row > 0:
                self.row -= 1
                text = self.line.text
                index = len(text)
            index = len(text[:index].rstrip())
            while index and not text[index - 1].isspace():
                index -= 1
        else:
            while index < len(text) and not text[index].isspace():
                index += 1
            while index < len(text) and text[index].isspace():
                index += 1
            if index == len(text) and self.row + 1 < len(self.lines):
                self.row += 1
                text = self.line.text
                index = len(text) - len(text.lstrip())
        self.col = self.visual_column(text[:index])

    def write_character(self, char):
        line = self.line
        index = self.character_index(line.text, self.col)
        left = line.text[:index]
        padding = max(0, self.col - self.visual_column(left))
        inside_tab = padding and line.text[index:index + 1] == "\t"
        left += " " * padding
        right = line.text[index + (not self.form.insert and not inside_tab):]
        updated = left + char + right
        self.changed = self.changed or updated != line.text
        line.text = updated
        self.col = self.visual_column(left + char)
        if self.wrap and self.visual_column(updated) > self.line_length:
            self.format_paragraph(at_limit=self.col > self.line_length)
        self.col = min(self.col, self.line_length + 1)

    def tab(self):
        column = self.col + self.tab_size - self.col % self.tab_size
        if self.col >= self.visual_column(self.line.text):
            self.write_character("\t")
        elif self.form.insert:
            self.write_character(" " * (column - self.col))
        else:
            self.col = min(column, self.line_length)

    def newline(self):
        line = self.line
        if self.form.insert:
            index = self.character_index(line.text, self.col)
            self.lines[self.row:self.row + 1] = [MemoLine(line.text[:index], HARD_BREAK),
                                                  MemoLine(line.text[index:], line.ending)]
            self.changed = True
        elif self.row + 1 == len(self.lines):
            line.ending = HARD_BREAK
            self.lines.append(MemoLine(""))
            self.changed = True
        self.row += 1
        self.col = 0
        self.start_col = 0

    def delete(self, code):
        line = self.line
        index = self.character_index(line.text, self.col)
        if code == 8:
            if self.col == 0:
                return
            self.col -= 1
            index = self.character_index(line.text, self.col)
        if code == 25:
            self.lines.pop(self.row)
            if not self.lines:
                self.lines.append(MemoLine(""))
            if self.row == len(self.lines):
                self.row -= 1
                self.line.ending = ""
            self.changed = True
        elif index < len(line.text):
            end = index + 1
            if code == 20:
                word = re.match(r"\s*\S+", line.text[index:])
                end = index + len(word[0]) if word else len(line.text)
            trailing_soft_space = code == 7 and line.ending == SOFT_BREAK and not line.text[index:].strip()
            line.text = line.text[:index] + line.text[end:]
            self.changed = True
            if self.wrap and trailing_soft_space:
                self.format_paragraph()
        elif code == 7 and self.col == self.visual_column(line.text) and self.row + 1 < len(self.lines):
            following = self.lines.pop(self.row + 1)
            line.text += following.text
            line.ending = following.ending
            self.changed = True
            if self.wrap and self.visual_column(line.text) > self.line_length:
                self.format_paragraph()

    def toggle_insert(self):
        self.form.insert = not self.form.insert
        self.paint_scoreboard()

    def paint_scoreboard(self):
        if self.editable and self.form.scoreboard:
            row, col = self.screen.row, self.screen.col
            self.screen.write(0, max(0, self.screen.column_count - 20), "<insert>" if self.form.insert else " " * 8)
            self.screen.cursor(row, col)

    def action(self, code, char=None):
        if char is not None:
            if self.editable:
                self.write_character(char)
        elif code == 27:
            return self.original
        elif code == 23:
            return self.text if self.editable else self.original
        elif code in (3, 5, 18, 24, 29, 30, 31, ME_BOTTOMRIGHT):
            step = max(1, self.height - 1)
            row = {
                3: self.row + step, 5: self.row - 1, 18: self.row - step, 24: self.row + 1,
                29: self.start_row, 30: len(self.lines) - 1, 31: 0, ME_BOTTOMRIGHT: self.start_row + step,
            }[code]
            self.row = max(0, min(row, len(self.lines) - 1))
            if code in (29, 31):
                self.col = 0
            elif code in (30, ME_BOTTOMRIGHT):
                self.col = self.visual_column(self.line.text)
        elif code in (1, 4, 6, 19):
            self.col = {
                1: 0, 4: max(self.col, min(self.col + 1, self.line_length)),
                6: self.visual_column(self.line.text.rstrip(" ")),
                19: max(0, self.col - 1),
            }[code]
        elif code in (26, ME_WORDRIGHT):
            self.word_move(-1 if code == 26 else 1)
        elif self.editable:
            if code == 22:
                self.toggle_insert()
            elif code == 13:
                self.newline()
            elif code in (7, 8, 20, 25):
                self.delete(code)
            elif code == 2:
                self.format_paragraph()
            elif code == 9:
                self.tab()
        return None

    def callback_action(self, callback, mode, code=0):
        value = callback(mode, self.row + 1, self.col)
        response = int(value) if type(value) in NUMERIC_TYPES else 0
        if response == ME_TOGGLEWRAP:
            self.wrap = not self.wrap
        elif response == ME_TOGGLESCROLL:
            self.scroll = not self.scroll
        elif response == ME_DATA and mode in (ME_UNKEY, ME_UNKEYX) and 0 < code <= 255:
            self.action(0, bytes((code,)).decode("cp437"))
        elif mode in (ME_UNKEY, ME_UNKEYX):
            if response == 0:
                return self.action(code)
            if 1 <= response <= 31 or response in (ME_WORDRIGHT, ME_BOTTOMRIGHT):
                return self.action(response)
        elif mode == ME_INIT and response == 22:
            self.toggle_insert()
        return response if mode == ME_INIT else None

    def run(self, callback, display_only):
        screen = self.screen
        style = screen.cursor_style
        try:
            if callback:
                while self.callback_action(callback, ME_INIT):
                    pass
            self.format_buffer()
            self.paint_scoreboard()
            self.paint()
            if display_only:
                screen.cursor(self.top + self.height - 1, self.left + self.width)
                return self.original
            idle = True
            while True:
                if callback and idle and not screen.injected_keys:
                    self.callback_action(callback, ME_IDLE)
                event = next(screen.events(), None)
                if event is None:
                    return self.original
                key, code = event
                idle = True
                if key == "ctrl-right":
                    result = self.action(ME_WORDRIGHT)
                elif callback and (code in CONFIGURABLE or (code not in MEMO_KEYS and (len(key) != 1 or code < 32))):
                    result = self.callback_action(callback, ME_UNKEYX if self.changed else ME_UNKEY, code)
                    idle = False
                else:
                    char = key if len(key) == 1 and code >= 32 else None
                    result = self.action(code, char)
                if result is not None:
                    return result
                self.paint()
        finally:
            screen.set_cursor_style(style)


def memoedit(form, invoke, text=None, top=None, left=None, bottom=None, right=None, edit_mode=None,
             user_function=None, line_length=None, tab_size=None, text_row=None, text_column=None,
             window_row=None, window_column=None):
    screen = form.terminal

    def number(value, default):
        return int(value) if type(value) in NUMERIC_TYPES else default

    top, left = number(top, 0), number(left, 0)
    bottom, right = number(bottom, screen.row_count - 1), number(right, screen.column_count - 1)
    if not (0 <= top <= bottom < screen.row_count and 0 <= left <= right < screen.column_count):
        raise ValueError("Invalid MEMOEDIT rectangle")
    line_length = max(1, number(line_length, right - left))
    tab_size = max(1, number(tab_size, 4))
    text_row = max(0, number(text_row, 1) - 1)
    text_column = max(0, number(text_column, 0))
    window_row = max(0, min(number(window_row, 0), bottom - top))
    window_column = max(0, min(number(window_column, screen.col), right - left))
    name = user_function.strip().upper() if isinstance(user_function, str) else ""
    callback = (lambda mode, row, col: invoke(name, [mode, row, col])) if name else None
    editor = MemoEditor(form, text if isinstance(text, str) else "", (top, left, bottom, right),
                        edit_mode is not False, line_length, tab_size,
                        (text_row, text_column), (window_row, window_column))
    return editor.run(callback, display_only=user_function is False)
