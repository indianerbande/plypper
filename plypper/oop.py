"""Text-mode objects used by the OOP compatibility profile."""

from .forms import Editor, Get
from .terminal import color_attribute


SINGLE_FRAME = "┌─┐│┘─└│"
DOUBLE_FRAME = "╔═╗║╝═╚║"


def center(text, width):
    text = text[:width]
    return (" " * ((width - len(text)) // 2) + text).ljust(width)


def region(screen):
    return 0, 0, screen.row_count - 1, screen.column_count - 1


class ScreenSnapshot:
    def __init__(self, screen, bounds=None):
        self.screen = screen
        self.bounds = bounds if bounds is not None else region(screen)
        self.cells = screen.save(*self.bounds)
        self.cursor = screen.row, screen.col
        self.style = screen.cursor_style
        self.colors = screen.colors.copy()

    def restore(self):
        self.screen.restore_screen(*self.bounds, self.cells)
        self.screen.colors = self.colors
        self.screen.set_cursor_style(self.style)
        self.screen.cursor(*self.cursor)


def draw_frame(screen, bounds, frame, fill, surface, light, dark):
    top, left, bottom, right = bounds
    tl, horizontal, tr, vertical, br, lower, bl, vertical_left = frame
    screen.write(top, left, tl + horizontal * (right - left - 1), light)
    screen.write(top, right, tr, dark)
    for row in range(top + 1, bottom):
        screen.write(row, left, vertical_left, light)
        screen.write(row, left + 1, fill * (right - left - 1), surface)
        screen.write(row, right, vertical, dark)
    screen.write(bottom, left, bl, light)
    screen.write(bottom, left + 1, lower * (right - left - 1) + br, dark)


def draw_shadow(screen, bounds, attribute=0x08):
    top, left, bottom, right = bounds
    rows, _ = screen.readable_screen()
    shadow_end = min(right + 3, screen.column_count)
    for row in range(top + 1, min(bottom + 1, screen.row_count)):
        if right + 1 < shadow_end:
            screen.write(row, right + 1, rows[row][right + 1:shadow_end], attribute)
    if bottom + 1 < screen.row_count and left + 2 < shadow_end:
        screen.write(bottom + 1, left + 2, rows[bottom + 1][left + 2:shadow_end], attribute)


def next_key(screen):
    event = next(screen.events(), None)
    if event is None:
        raise ValueError("OOP input ended while waiting for a key")
    return event[0]


class OopObject:
    properties = {}
    methods = {}

    def __init__(self, screen):
        self.screen = screen

    @property
    def class_name(self):
        return type(self).__name__.upper()

    def get(self, name):
        if name in self.properties:
            return getattr(self, self.properties[name])
        return self.send(name, ())

    def set(self, name, value):
        setattr(self, self.properties[name], value)

    def send(self, name, args):
        if name == "CLASSNAME":
            return self.class_name
        if name in self.properties and not args:
            return self.get(name)
        return getattr(self, self.methods[name])(*args)


class OopSystem(OopObject):
    class_name = "SYSTEM"
    methods = {"UNSETSYSTEM": "unset"}

    def __init__(self, screen):
        super().__init__(screen)
        self.saved = ScreenSnapshot(screen)
        screen.set_color("W+/B,W+/R")
        screen.set_cursor_style(0)

    def unset(self):
        self.saved.restore()


class Desktop(OopObject):
    properties = {"HEADLINE": "headline", "FOOTLINE": "footline"}
    methods = {"NEWDESKTOP": "configure", "SHOW": "show", "HIDE": "hide", "REFRESH": "refresh"}

    def __init__(self, screen):
        super().__init__(screen)
        self.saved = None
        self.configure()

    def configure(self, headline=None, footline=None, filler=None):
        self.headline = headline or ""
        self.footline = footline or ""
        self.filler = (filler or " ")[:1]
        return self

    def show(self):
        if self.saved is None:
            self.saved = ScreenSnapshot(self.screen)
        self.refresh()
        return self

    def refresh(self):
        screen = self.screen
        _, _, bottom, right = region(screen)
        draw_frame(screen, (1, 0, bottom - 1, right), SINGLE_FRAME, self.filler, 0x17, 0x19, 0x10)
        screen.write(0, 0, center(self.headline, screen.column_count), 0x70)
        screen.write(bottom, 0, center(self.footline, screen.column_count), 0x70)
        return self

    def hide(self):
        if self.saved is not None:
            self.saved.restore()
            self.saved = None
        return self


class PromptMenu(OopObject):
    properties = {"ACTIVE": "active"}
    methods = {"NEWMENU": "configure", "ADDPROMPT": "add_prompt", "MENUEVENT": "menu_event", "HIDE": "hide"}

    def __init__(self, screen):
        super().__init__(screen)
        self.prompts = []
        self.saved = None
        self.configure()

    def configure(self, row=0, col=0, wrap=False, active=None, boxed=False, double=False):
        self.row, self.col = int(row), int(col)
        self.wrap = bool(wrap)
        self.active = int(active or 1)
        self.boxed, self.double = bool(boxed), bool(double)
        return self

    def add_prompt(self, caption):
        self.prompts.append(caption)
        return self

    def paint_prompt(self, index, width, selected=None):
        prompt = self.prompts[index].ljust(width)
        if selected is None:
            selected = index + 1 == self.active
        row = self.row + index
        self.screen.write(row, self.col, prompt, 0x4F if selected else 0x1F)
        start = len(prompt) - len(prompt.lstrip())
        if start < len(prompt):
            self.screen.write(row, self.col + start, prompt[start], 0x4C if selected else 0x1B)

    def menu_event(self):
        if not self.prompts:
            self.active = 0
            return 0
        self.active = max(1, min(self.active, len(self.prompts)))
        width = max(map(len, self.prompts))
        if self.saved is None:
            self.saved = ScreenSnapshot(self.screen)
        if self.boxed:
            bounds = self.row - 1, self.col - 2, self.row + len(self.prompts), self.col + width + 1
            draw_shadow(self.screen, bounds)
            draw_frame(self.screen, bounds, DOUBLE_FRAME if self.double else SINGLE_FRAME,
                       " ", 0x1F, 0x19, 0x10)
        for index in range(len(self.prompts)):
            self.paint_prompt(index, width)
        while True:
            key = next_key(self.screen)
            if key == "enter":
                self.paint_prompt(self.active - 1, width, False)
                return self.active
            if key == "esc":
                self.paint_prompt(self.active - 1, width, False)
                self.active = 0
                return 0
            previous = self.active
            if key in ("up", "down"):
                offset = 1 if key == "down" else -1
                target = self.active + offset
                self.active = (target - 1) % len(self.prompts) + 1 if self.wrap else max(
                    1, min(len(self.prompts), target))
            elif len(key) == 1 and key.isprintable():
                match = next((number for number, caption in enumerate(self.prompts, 1)
                              if caption.lstrip().casefold().startswith(key.casefold())), None)
                if match is not None:
                    self.active = match
                    self.paint_prompt(previous - 1, width)
                    self.paint_prompt(match - 1, width, False)
                    return match
            if previous != self.active:
                self.paint_prompt(previous - 1, width)
                self.paint_prompt(self.active - 1, width)

    def hide(self):
        if self.saved is not None:
            self.saved.restore()
            self.saved = None
        return self


def draw_panel(screen, headline, width, height, *, title_color=0x6E):
    width = min(width, screen.column_count - 2)
    top = (screen.row_count - height) // 2
    left = (screen.column_count - 1 - width) // 2
    bottom, right = top + height - 1, left + width - 1
    bounds = top, left, bottom, right
    draw_shadow(screen, bounds)
    screen.write(top, left, center(headline, width), title_color)
    draw_frame(screen, (top + 1, left, bottom, right), SINGLE_FRAME, " ", 0x70, 0x7F, 0x78)
    return top, left, width


class Decision(OopObject):
    properties = {"NANSWER": "number", "CANSWER": "caption"}
    methods = {"NEWDECISION": "configure", "DECIDE": "decide"}

    def __init__(self, screen):
        super().__init__(screen)
        self.configure()

    def configure(self, message=None, choices=None, headline=None, default=None):
        self.lines = (message or "").split("|")
        self.choices = [caption.strip() for caption in (choices or ["OK"])]
        self.headline = headline or ""
        self.number = max(1, min(len(self.choices), int(default or 1)))
        self.caption = ""
        return self

    def decide(self):
        screen = self.screen
        saved = ScreenSnapshot(screen)
        label_width = max(map(len, self.choices)) + 2
        buttons_width = (label_width + 3) * len(self.choices) - 1
        width = max(*map(len, self.lines), len(self.headline), buttons_width) + 4
        try:
            top, left, width = draw_panel(screen, self.headline, width, len(self.lines) + 7)
            for offset, line in enumerate(self.lines):
                screen.write(top + 2 + offset, left + 2, line[:width - 4], 0x70)
            row = top + 3 + len(self.lines)
            column = (screen.column_count - buttons_width) // 2
            while True:
                for index, caption in enumerate(self.choices):
                    start = column + index * (label_width + 3)
                    selected = index + 1 == self.number
                    light, dark = (0x78, 0x7F) if selected else (0x7F, 0x78)
                    draw_frame(screen, (row, start, row + 2, start + label_width + 1), SINGLE_FRAME,
                               " ", 0x70, light, dark)
                    padding = (label_width - len(caption) + 1) // 2
                    label = caption.rjust(len(caption) + padding).ljust(label_width)
                    screen.write(row + 1, start + 1, label, 0xF0 if selected else 0x70)
                key = next_key(screen)
                if key in ("esc", "enter"):
                    self.number = self.number if key == "enter" else 0
                    self.caption = self.choices[self.number - 1] if self.number else ""
                    return self.number
                if key in ("left", "right", "tab", "backtab"):
                    offset = 1 if key in ("right", "tab") else -1
                    self.number = (self.number - 1 + offset) % len(self.choices) + 1
        finally:
            saved.restore()


class Window(OopObject):
    methods = {"NEWWINDOW": "configure", "SHOW": "show", "HIDE": "hide"}

    def __init__(self, screen):
        super().__init__(screen)
        self.saved = None

    def configure(self, top=None, left=None, bottom=None, right=None, color=None, shadow_color=None, shadow=None):
        screen = self.screen
        self.bounds = (int(top or 0), int(left or 0),
                       screen.row_count - 1 if bottom is None else int(bottom),
                       screen.column_count - 1 if right is None else int(right))
        self.color = screen.standard if color is None else color_attribute(color.split(",")[0])
        self.shadow_color = 0x08 if shadow_color is None else color_attribute(shadow_color)
        self.shadow = shadow is not False
        return self

    def show(self):
        screen = self.screen
        top, left, bottom, right = self.bounds
        if self.saved is None:
            self.saved = ScreenSnapshot(screen, (top, left, min(bottom + 1, screen.row_count - 1),
                                                 min(right + 2, screen.column_count - 1)))
        if self.shadow:
            draw_shadow(screen, self.bounds, self.shadow_color)
        for row in range(top, bottom + 1):
            screen.write(row, left, " " * (right - left + 1), self.color)
        return self

    def hide(self):
        if self.saved is not None:
            self.saved.restore()
            self.saved = None
        return self


class Message(Window):
    methods = {"NEWMESSAGE": "configure", "SHOW": "show", "HIDE": "hide"}

    def configure(self, text=None, headline=None, timeout=None, colors=None, restore=True):
        self.lines = (text or "").split("|")
        self.headline = headline or ""
        self.timeout = timeout
        self.auto_restore = restore is not False
        return self

    def show(self):
        if self.saved is None:
            self.saved = ScreenSnapshot(self.screen)
        width = max(*map(len, self.lines), len(self.headline)) + 4
        top, left, width = draw_panel(self.screen, self.headline, width, len(self.lines) + 4)
        for offset, line in enumerate(self.lines):
            self.screen.write(top + 2 + offset, left + 2, line[:width - 4], 0x70)
        if self.timeout is None or not self.timeout:
            next_key(self.screen)
        elif self.screen.display:
            self.screen.pause(float(self.timeout) * 1000)
        if self.auto_restore:
            self.hide()
        return self


def yes_no(screen, headline, message, default=None):
    if isinstance(default, str):
        default = 2 if default.strip().upper() == "NEIN" else 1
    dialog = Decision(screen).configure(message, ["Ja", "Nein"], headline, default)
    dialog.decide()
    return dialog.caption.upper() or "OA"


def input_bounds(screen, lines, title_width, width):
    content_width = max(*map(len, lines), title_width, width + 4) + 1
    height = len(lines) + 7
    top = (screen.row_count - height) // 2
    left = (screen.column_count - content_width) // 2 - 2
    bottom, right = top + height - 1, left + content_width + 2
    return top, left, bottom, right


def paint_input(screen, bounds, lines, headline, picture):
    top, left, bottom, right = bounds
    content_width = right - left - 2
    window = Window(screen).configure(top, left, bottom, right, "N/W")
    window.show()
    try:
        screen.write(top, left, center(headline, content_width + 3), 0x6E)
        for offset, line in enumerate(lines):
            screen.write(top + 2 + offset, left + 2, line, 0x70)
        upper_edge = top + len(lines) + 3
        draw_frame(screen, (upper_edge, left + 2, bottom - 1, right - 2), SINGLE_FRAME, " ", 0x70, 0x78, 0x7F)
        row = upper_edge + 1
        col = left + (content_width - len(picture) + 4) // 2
    except BaseException:
        window.hide()
        raise
    return window, row, col


def input_box(screen, cell, initial, picture=None, width=None, message=None, headline=None):
    headline = headline or ""
    lines = (message or "").split("|")
    width = int(width) if width is not None else 15
    initial = " " * width if initial is None else str(initial)[:width].ljust(width)
    picture = picture or "X" * width
    bounds = input_bounds(screen, lines, len(headline), width)
    window, row, col = paint_input(screen, bounds, lines, headline, picture)
    try:
        field = Get(row, col, cell(initial), picture, None)
        editor = Editor(field)
        screen.set_cursor_style(1)
        while True:
            screen.write(row, col, editor.buffer, 0x70)
            screen.cursor(row, col + field.editable[editor.position])
            key = next_key(screen)
            if key == "esc":
                return field.cell.value.strip()
            if key == "enter":
                editor.assign()
                return field.cell.value.strip()
            editor.edit(key)
    finally:
        window.hide()
