"""Graphics menus for Flipper's keyboard and pointer event loop."""

from dataclasses import dataclass, field


@dataclass
class Button:
    bounds: tuple[int, int, int, int]
    code: int
    scan: bool
    label: str | None = None
    update: bool = True
    disabled: bool = False
    face: int | None = None

    def contains(self, x, y):
        left, top, right, bottom = self.bounds
        return left <= x <= right and top <= y <= bottom


@dataclass
class Menu:
    font: int
    gap: int
    view: int
    selected: int
    hover: bool
    style: int
    save: bool
    colors: tuple[int, ...]
    active: bool = False
    visible: bool = False
    backing: tuple | None = None
    buttons: dict[int, Button] = field(default_factory=dict)


@dataclass
class Scrollbar:
    start: int
    end: int
    position: int
    foreground: int
    background: int
    count: int
    index: int


class Menus:
    def __init__(self, flipper):
        self.flipper = flipper
        self.stacks = {}
        self.order = []
        self.colors = (7, 0, 0, 7, 8, 0, 0, 0, 1, 7, 1, 0, 8, 0)
        self.last_menu = 0
        self.last_item = 0
        self.tracking_popup = None
        self.exclusive = None
        self.scrollbars = {}

    def reset_video(self):
        for menu in self.stacks.values():
            menu.active = menu.visible = False
            menu.backing = None
        self.tracking_popup = None
        self.order.clear()
        self.scrollbars.clear()

    def open(self, font, gap, view, selected, hover, style, save):
        if view not in self.flipper.views or font not in self.flipper.fonts.styles:
            return 0
        handle = next((i for i in range(1, 25) if i not in self.stacks), 0)
        if handle:
            self.stacks[handle] = Menu(int(font), max(0, int(gap)), int(view), int(selected), bool(hover),
                                       int(style), bool(save), self.colors)
        return handle

    def set_colors(self, *values):
        if len(values) != len(self.colors):
            raise ValueError("MENU_COLOR requires fourteen attributes")
        self.colors = tuple(int(value) for value in values)

    def edit(self, handle, hover, enabled=None):
        if (menu := self.stacks.get(handle)) is not None:
            menu.hover = bool(hover)
            if enabled is not None:
                menu.active = bool(enabled) and menu.visible

    @staticmethod
    def _add(menu, button):
        index = 1
        while index in menu.buttons:
            index += 1
        menu.buttons[index] = button
        return index

    def item(self, handle, row, column, code, scan, label, update, disabled):
        menu = self.stacks.get(handle)
        if menu is None:
            return 0
        style = self.flipper.fonts.styles.get(menu.font)
        if style is None:
            return 0
        height, cell_width = style.font.height, style.font.cell_width
        x, y = int(column) * (cell_width + menu.gap), int(row) * (height + menu.gap)
        width = max(cell_width, len(label) * cell_width) + menu.gap
        button = Button((x, y, x + width - 1, y + height + menu.gap - 1),
                        int(code or 0), bool(scan), label, bool(update), bool(disabled))
        return self._add(menu, button)

    def button(self, handle, left, top, right, bottom, code, scan, update=1, face=None):
        menu = self.stacks.get(handle)
        if menu is None:
            return 0
        left, right = sorted((int(left), int(right)))
        top, bottom = sorted((int(top), int(bottom)))
        return self._add(menu, Button((left, top, right, bottom), int(code or 0), bool(scan),
                                      update=bool(update), face=None if face is None else int(face)))

    def button_edit(self, handle, index, disabled, label):
        menu = self.stacks.get(handle)
        button = menu.buttons.get(index) if menu else None
        if button is None:
            return
        if disabled is not False and disabled is not None:
            button.disabled = bool(disabled)
        if isinstance(label, str):
            button.label = label
        if menu.visible:
            self._paint(menu)

    def _lookup(self, handle):
        if handle is None:
            handle = self.order[-1] if self.order else next(reversed(self.stacks), 0)
        return self.stacks.get(handle)

    def count(self, handle=None):
        menu = self._lookup(handle)
        return len(menu.buttons) if menu else 0

    def current(self, handle=None):
        menu = self._lookup(handle)
        return menu.selected if menu else 0

    def active(self, handle):
        menu = self.stacks.get(handle)
        return int(menu is not None and menu.active)

    def wake(self, handle):
        menu = self.stacks.get(handle)
        if menu is None or menu.view not in self.flipper.views:
            return
        if handle not in self.order:
            self.order.append(handle)
        if not menu.visible and menu.save and self.flipper.screen.pointer.buttons:
            self.tracking_popup = handle
        menu.visible = menu.active = True
        self._paint(menu, capture=menu.save and menu.backing is None)

    def sleep(self, handle):
        menu = self.stacks.get(handle)
        if menu is None:
            return
        menu.visible = menu.active = False
        if handle == self.tracking_popup:
            self.tracking_popup = None
        if handle in self.order:
            self.order.remove(handle)
        flipper = self.flipper
        if menu.backing is not None and menu.view in flipper.views:
            current_view = flipper.view_handle
            flipper.view_handle = menu.view
            try:
                flipper._blit(*menu.backing, 1)
            finally:
                flipper.view_handle = current_view
        menu.backing = None

    def clear_button(self, handle, index):
        menu = self.stacks.get(handle)
        if menu is None or index not in menu.buttons:
            return 0
        del menu.buttons[index]
        if menu.selected == index:
            menu.selected = 0
        if menu.visible:
            if menu.save:
                self.sleep(handle)
                self.wake(handle)
            else:
                self._paint(menu)
        return index

    def clear(self, handle):
        self.sleep(handle)
        menu = self.stacks.pop(handle, None)
        return len(menu.buttons) if menu else 0

    def clear_all(self):
        handles = tuple(self.stacks)
        for handle in reversed(handles):
            self.clear(handle)
        return len(handles)

    def only(self, handle):
        if handle not in self.stacks:
            return 0
        menu = self.stacks[handle]
        was_visible, was_active = menu.visible, menu.active
        self.wake(handle)
        previous = self.exclusive
        self.exclusive = handle
        try:
            while True:
                category = self.flipper.key_press()
                if category == 32:
                    return self.last_item
                if category == 2 and self.flipper.last_ascii == 27:
                    return 0
        finally:
            self.exclusive = previous
            if not was_visible:
                self.sleep(handle)
            else:
                menu.active = was_active

    def _active(self):
        if self.exclusive is not None:
            menu = self.stacks[self.exclusive]
            yield self.exclusive, menu
        else:
            for handle in reversed(self.order):
                menu = self.stacks[handle]
                if menu.active:
                    yield handle, menu

    def _find(self, x, y, *, enabled_only=True):
        for handle, menu in self._active():
            view = self.flipper.views.get(menu.view)
            if view is None:
                continue
            for index, button in reversed(tuple(menu.buttons.items())):
                if (not enabled_only or not button.disabled) and button.contains(x - view.x, y - view.y):
                    return handle, menu, index, button
        return None

    def hot(self, x, y):
        hit = self._find(x, y, enabled_only=False)
        return hit[2] if hit else 0

    def pointer(self, x, y, pressed):
        hit = self._find(x, y)
        if hit is None:
            return False
        handle, menu, index, button = hit
        if pressed or menu.hover:
            self._highlight(menu, index, button)
        if pressed:
            self.last_menu, self.last_item = handle, index
        return pressed

    def key(self, ascii_code, scan_code):
        for handle, menu in self._active():
            for i, button in menu.buttons.items():
                code = scan_code if button.scan else ascii_code
                if not button.disabled and code != 0 and code == button.code:
                    self._highlight(menu, i, button)
                    self.last_menu, self.last_item = handle, i
                    return True
        return False

    def _highlight(self, menu, index, button):
        if button.update and menu.selected != index:
            menu.selected = index
            self._paint(menu)

    def scrollbar(self, orientation, start, end, position, foreground, background, count, index=1):
        if orientation not in (0, 1) or count < 1:
            return
        start, end = sorted((int(start), int(end)))
        bar = Scrollbar(start, end, int(position), int(foreground), int(background), int(count),
                        min(int(count), max(1, int(index))))
        self.scrollbars[int(orientation)] = bar
        self._paint_scrollbar(orientation, bar)

    def scroll_hit(self, orientation):
        bar = self.scrollbars.get(orientation)
        pointer = self.flipper.last_pointer
        if bar is None or pointer is None or not pointer.buttons & 1:
            return 0
        x, y = pointer.x - self.flipper.view.x, pointer.y - self.flipper.view.y
        along, across = (y, x) if orientation else (x, y)
        if not bar.start <= along <= bar.end or abs(across - bar.position) > 4:
            return 0
        first, last = self._track(bar)
        if along < first:
            index = bar.index - 1
        elif along > last:
            index = bar.index + 1
        else:
            index = 1 + round((along - first) * (bar.count - 1) / max(1, last - first))
        bar.index = min(bar.count, max(1, index))
        self._paint_scrollbar(orientation, bar)
        return bar.index

    @staticmethod
    def _track(bar):
        arrow_size = min(8, (bar.end - bar.start) // 3)
        return bar.start + arrow_size, bar.end - arrow_size

    def _paint_scrollbar(self, orientation, bar):
        flipper = self.flipper
        before = flipper.fill_pattern, flipper.xor, flipper.active_point
        flipper.fill_pattern, flipper.xor = 1, 0
        first, last = self._track(bar)
        thumb = first + round((last - first) * (bar.index - 1) / max(1, bar.count - 1))
        try:
            for start, end, color in ((bar.start, bar.end, bar.background),
                                      (bar.start, first - 1, bar.foreground),
                                      (last + 1, bar.end, bar.foreground),
                                      (max(first, thumb - 2), min(last, thumb + 2), bar.foreground)):
                if start <= end:
                    if orientation:
                        flipper.box(bar.position - 4, start, bar.position + 4, end, color)
                    else:
                        flipper.box(start, bar.position - 4, end, bar.position + 4, color)
        finally:
            flipper.fill_pattern, flipper.xor, flipper.active_point = before

    def _paint(self, menu, *, capture=False):
        flipper = self.flipper
        if flipper.terminal.graphics is not flipper.screen or not menu.buttons or menu.view not in flipper.views:
            return
        left, top, right, bottom = zip(*(button.bounds for button in menu.buttons.values()))
        box = min(left), min(top), max(right), max(bottom)
        if menu.style == 1:
            box = 0, 0, flipper.views[menu.view].width - 1, max(bottom)
        low, low_bg, high, high_bg, off, off_bg, box_bg, raised = menu.colors[:8]
        border, edge, thickness, shadow, shadow_color, shadow_size = menu.colors[8:]
        if menu.style and border:
            margin = max(0, min(16, thickness))
            box = box[0] - margin, box[1] - margin, box[2] + margin, box[3] + margin
        shade = max(0, min(32, shadow_size)) if menu.style >= 2 and shadow else 0
        saved = flipper.view_handle, flipper.fill_pattern, flipper.line_pattern, flipper.xor, flipper.active_point
        text_position = flipper.fonts.position
        try:
            flipper.view_handle, flipper.fill_pattern, flipper.line_pattern, flipper.xor = menu.view, 1, 0xFFFF, 0
            x, y, end_x, end_y = box
            if capture:
                backing = flipper._capture(x, y, end_x + shade, end_y + shade)
                if backing is not None:
                    menu.backing = max(0, x), max(0, y), backing
            if shade:
                flipper.box(x + shade, y + shade, end_x + shade, end_y + shade, shadow_color)
            if menu.style:
                flipper.box(*box, box_bg)
                if border:
                    flipper.fill_pattern = 0
                    flipper.box(*box, edge)
                    flipper.fill_pattern = 1
            for index, button in menu.buttons.items():
                fg, bg = (off, off_bg) if button.disabled else (high, high_bg) if index == menu.selected else (low, low_bg)
                if button.face is not None:
                    bg = button.face
                flipper.box(*button.bounds, bg)
                lx, ly, rx, by = button.bounds
                if raised:
                    flipper.line(lx, ly, rx, ly, edge)
                    flipper.line(lx, ly, lx, by, edge)
                if button.label is not None and (style := flipper.fonts.styles.get(menu.font)) is not None:
                    flipper.fonts._paint(lx, ly, button.label, style, (fg, -1), fixed=True)
        finally:
            flipper.view_handle, flipper.fill_pattern, flipper.line_pattern, flipper.xor, flipper.active_point = saved
            flipper.fonts.position = text_position
