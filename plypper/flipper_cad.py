"""Flipper's retained CAD drawing, layer stack and mouse-driven editing."""

from copy import deepcopy
from dataclasses import replace
from decimal import Decimal
from math import atan2, ceil, cos, degrees, floor, radians, sin
from struct import error as StructError

from .flipper_cad_file import CURVES, LINES, Group, Layer, Shape, read_drawing, write_drawing
from .numeric import NUMERIC_TYPES
from .storage import FilePaths, atomic_write, data_path


SETTINGS = (0, 1, 1, 3, 8, 1, 1, 2, 8, 32, 27, 79 << 8, 71 << 8, 81 << 8,
            73 << 8, 82 << 8, 13, 1, 0, 1, -1)


def rectangle(points):
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs), max(ys)


def projection(point, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = dx * dx + dy * dy
    t = max(0, min(1, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / length)) if length else 0
    return a[0] + t * dx, a[1] + t * dy


def segment_in_box(a, b, bounds):
    start, stop = 0, 1
    for v, w, low, high in zip(a, b, bounds[:2], bounds[2:]):
        if v == w:
            if not low <= v <= high:
                return False
        else:
            t1, t2 = sorted(((low - v) / (w - v), (high - v) / (w - v)))
            start, stop = max(start, t1), min(stop, t2)
            if start > stop:
                return False
    return True


class Cad:
    def __init__(self, flipper):
        self.flipper = flipper
        self.layers = {0: Layer(status=0)}
        self.current = 0
        self.settings = list(SETTINGS)
        self.hot = None
        self.hot_layer = self.hot_number = self.hot_seq = 0
        self.hot_shape = self.hot_vertex = 0
        self.hot_position = (0, 0)
        self.hot_view = -1
        self.grid = False
        self.grid_color, self.grid_x, self.grid_y = 7, 10, 10
        self.start = self.end = (0, 0)
        self.radius = 0
        self.enter_flag = 1

    def setup(self, index, value=None):
        index = int(index)
        if 0 < index < len(self.settings):
            if value is None:
                return self.settings[index]
            self.settings[index] = int(value)
            if index == 20:
                self.hot_view = int(value)

    def layer_open(self, color=7):
        handle = next((i for i in range(1, 16) if i not in self.layers), 0)
        if handle:
            self.layers[handle] = Layer(int(color))
            self.current = handle
            self.hot = None
        return handle

    def layer_close(self, index):
        if not index or index not in self.layers:
            return 0
        del self.layers[index]
        if self.hot_layer == index:
            self.hot = None
        self.remap()
        return 1

    def layer_num(self):
        # The DOS allocator returns the contiguous prefix of allocated slots.
        return next((i - 1 for i in range(1, 16) if i not in self.layers), 15)

    def layer_current(self, index=None):
        previous = self.current
        if index and index in self.layers:
            self.current = int(index)
        return previous

    def layer_count(self, index=None):
        layer = self.layers.get(self.current if index is None else index)
        return len(layer.groups) if layer is not None else -1

    def layer_on(self, index, status=None):
        if index in self.layers and status in (0, 1, 2):
            self.layers[index].status = int(status)
            self.remap()

    def layer_info(self, index=None, descriptions=None, marks=None):
        layer = self.layers.get(self.current if index is None else index)
        if layer is not None:
            count = len(layer.groups) if descriptions is None else min(len(layer.groups), len(descriptions))
            for i, group in enumerate(layer.groups[:count]):
                if descriptions is not None:
                    descriptions[i] = group.shapes[0].description
                if marks is not None and i < len(marks):
                    marks[i] = int(group.marked)
            return count

    def set_hot_view(self, view):
        self.setup(20, view)

    def selected(self, mode):
        if mode == 4:
            if self.hot is not None and self.hot_layer in self.layers:
                yield self.hot_layer, self.hot
            return
        if mode not in (0, 1, 2, 3):
            return
        for index, layer in self.layers.items():
            if mode in (0, 1) and not index or mode == 2 and index != self.current or mode == 3 and index != 0:
                continue
            for group in layer.groups:
                if mode != 1 or group.marked:
                    yield index, group

    def add(self, kind, color, fill, pattern, data, description="", append=0):
        kind = int(kind)
        layer = self.layers.get(self.current)
        if layer is None or not self.current or not isinstance(data, list):
            return 0
        if kind in LINES and len(data) >= 3 and 1 <= int(data[2]) <= len(data) // 3:
            data = list(data[:3 * int(data[2])])
        elif kind in CURVES and len(data) >= 6:
            data = list(data[:6])
        elif kind == 20 and len(data) >= 9 and isinstance(data[8], str):
            data = list(data[:9])
        else:
            return 0
        if any(type(value) not in NUMERIC_TYPES for value in (data[:-1] if kind == 20 else data)):
            return 0
        shape = Shape(kind, int(color), int(fill), int(pattern), description or "", data)
        if append and layer.groups:
            layer.groups[-1].shapes.append(shape)
        else:
            layer.groups.append(Group([shape]))
        if layer.status and self.flipper.terminal.graphics is self.flipper.screen:
            self.draw(shape, self.effective_color(layer, layer.groups[-1], shape))
        return len(layer.groups)

    def find(self, number, layer=None):
        # The shipped FLIP5 entry searches layer one, including when a
        # second argument or a different current layer is supplied.
        index = 1
        entries = self.layers.get(index)
        if entries is not None and 1 <= number <= len(entries.groups):
            self.hot_layer = index
            self.hot = entries.groups[int(number) - 1]
            return int(number)
        return 0

    def effective_color(self, layer, group, shape):
        return self.settings[4] if group.marked else layer.color if shape.color == -1 else shape.color

    def color(self):
        if self.hot is None:
            return 0
        return self.effective_color(self.layers[self.hot_layer], self.hot, self.hot.shapes[0])

    def obj_array(self):
        result = []
        if self.hot is not None:
            layer = self.layers[self.hot_layer]
            for i, s in enumerate(self.hot.shapes):
                c = self.effective_color(layer, self.hot, s) if not i else layer.color if s.color == -1 else s.color
                result.extend((s.kind, c, s.fill, s.pattern, s.description, *s.data))
        return result

    def array_points(self, array):
        values = self.obj_array()
        size = min(len(values), len(array))
        array[:size] = values[:size]
        return len(values) + 1

    def edit(self, mode, color=None, fill=None, pattern=None, description=None, mark=None):
        groups = list(self.selected(mode))
        for _, group in groups:
            if type(mark) in NUMERIC_TYPES:
                group.marked = bool(mark)
            for shape in group.shapes:
                # The DOS entry takes the preceding numeric argument for these
                # three fields. Passing .F. leaves the corresponding field alone.
                for field, argument, prior in (("color", color, mode), ("fill", fill, color),
                                                ("pattern", pattern, fill)):
                    if type(argument) in NUMERIC_TYPES:
                        setattr(shape, field, int(prior or 0))
                if isinstance(description, str):
                    shape.description = description
        self.remap()
        return len(groups)

    def delete(self, mode):
        selected = list(self.selected(mode))
        for layer, group in selected:
            self.layers[layer].groups.remove(group)
            if group is self.hot:
                self.hot = None
        self.remap()
        return len(selected)

    def copy(self, source, number, target, move, x=None, y=None):
        if source not in self.layers or target not in self.layers:
            return 0
        groups = self.layers[source].groups
        if number == -1:
            original = (groups[-1] if groups else None) if source == 0 else self.hot
        else:
            original = groups[int(number) - 1] if 1 <= number <= len(groups) else None
        if original is None or original not in groups:
            return 0
        group = deepcopy(original)
        group.marked = False
        if x is not None and y is not None:
            ox, oy = group.shapes[0].anchors()[0]
            for shape in group.shapes:
                shape.move(x - ox, y - oy)
        if move:
            groups.remove(original)
            if self.hot is original:
                self.hot = None
        self.layers[target].groups.append(group)
        self.remap()
        return 1

    def to_buffer(self, move):
        self.copy(self.hot_layer, -1, 0, move)

    def from_buffer(self, move):
        self.copy(0, -1, self.current, move)

    def combine(self):
        selected = list(self.selected(1))
        if len(selected) < 2:
            return
        first = selected[0][1]
        for layer, group in selected[1:]:
            first.shapes.extend(group.shapes)
            self.layers[layer].groups.remove(group)
        self.hot_layer, self.hot = selected[0]
        self.remap()

    def split(self):
        for index, group in list(self.selected(1)):
            groups = self.layers[index].groups
            pos = groups.index(group)
            groups[pos:pos + 1] = [Group([shape], True) for shape in group.shapes]
            if self.hot is group:
                self.hot = groups[pos]
        self.remap()

    def view_xy(self, x, y):
        view = self.flipper.view
        result = []
        for v, (scale, origin, direction), size in ((x, view.world_x, view.width), (y, view.world_y, view.height)):
            if scale:
                p = floor((float(v) - float(origin)) * (size - 1) / float(scale) + .5)
                result.append(size - 1 - p if direction < 0 else p)
            else:
                result.append(0)
        return tuple(result)

    def world_xy(self, x, y):
        view = self.flipper.view
        result = []
        for v, (scale, origin, direction), size in ((x, view.world_x, view.width), (y, view.world_y, view.height)):
            if direction < 0:
                v = size - 1 - v
            coord = Decimal(str(v)) * Decimal(scale) / max(1, size - 1) + Decimal(origin)
            result.append(round(coord, 1))
        return tuple(result)

    def mouse_world(self):
        f = self.flipper
        pointer = f.screen.pointer
        return self.world_xy(pointer.x - f.view.x, pointer.y - f.view.y)

    def move_pointer(self, x, y):
        f = self.flipper
        px, py = self.view_xy(x, y)
        f.mouse_move(px + f.view.x, py + f.view.y)

    def paths(self, shape):
        d = shape.data
        anchors = [self.view_xy(x, y) for x, y in shape.anchors()]
        if shape.kind in LINES:
            prior = anchors[0]
            branch = None
            for end, cmd in zip(anchors[1:], d[5::3]):
                if cmd == 2 and branch is None:
                    branch = prior
                elif cmd != 2 and branch is not None:
                    prior, branch = branch, None
                if shape.kind == 1 or cmd in (3, 4):
                    yield [prior, (end[0], prior[1]), end, (prior[0], end[1]), prior]
                elif cmd:
                    yield [prior, end]
                prior = end
        elif shape.kind in CURVES:
            x, y = anchors[0]
            edge = self.view_xy(d[0] + d[2], d[1] + d[3])
            a, b = abs(edge[0] - x), abs(edge[1] - y)
            start, extent = (0, 3600) if shape.kind in (10, 11) else (int(d[4]), int(d[5]))
            steps = max(1, min(3600, ceil(radians(abs(extent) / 10) * max(a, b))))
            points = []
            for n in range(steps + 1):
                angle = radians((start + n * extent / steps) / 10)
                p = (x + round(a * cos(angle)), y - round(b * sin(angle)))
                if not points or p != points[-1]:
                    points.append(p)
            if shape.kind in (14, 15):
                points.extend(((x, y), points[0]))
            elif shape.kind in (16, 17):
                points.append(points[0])
            yield points
        else:
            x, y = anchors[0]
            style = self.flipper.fonts._style(shape.pattern)
            width = (style.font.cell_width if style else 8) * int(d[4]) * len(d[8])
            height = (style.font.height if style else 8) * int(d[5])
            left = x - (0, width // 2, width)[int(d[2]) % 3]
            top = y - (0, height, height // 2, height - 1)[int(d[3]) % 4]
            yield [(left, top), (left+width, top), (left+width, top+height),
                   (left, top+height), (left, top)]

    def handles(self, shape):
        if shape.kind in CURVES:
            l, t, r, b = self.bounds(shape)
            return [(x, y) for x in (l, (l + r) // 2, r) for y in (t, (t + b) // 2, b)]
        handles = dict.fromkeys(self.view_xy(x, y) for x, y in shape.anchors())
        for path in self.paths(shape):
            for a, b in zip(path, path[1:]):
                handles[a] = handles[b] = None
                handles[((a[0] + b[0]) // 2, (a[1] + b[1]) // 2)] = None
        return handles

    def bounds(self, shape):
        points = [p for path in self.paths(shape) for p in path]
        return rectangle(points or [self.view_xy(*shape.anchors()[0])])

    def draw(self, shape, color, marked=False):
        f = self.flipper
        fill, line = f.fill_pattern, f.line_pattern
        try:
            if shape.kind == 20:
                d = shape.data
                fonts = f.fonts
                style = fonts._style(shape.pattern)
                if style is None:
                    return
                style = replace(style, alignment=(0, 2, 1, 3)[int(d[3]) % 4],
                                magnify_x=max(1, int(d[4])), magnify_y=max(1, int(d[5])),
                                rotation=int(d[6]) if style.font.stroke else int(d[6]) // 900 % 4)
                j, direction = fonts.justification, fonts.direction
                try:
                    fonts.justification, fonts.direction = int(d[2]), int(d[7])
                    fonts._paint(*self.view_xy(*d[:2]), d[8], style, (color, shape.fill))
                finally:
                    fonts.justification, fonts.direction = j, direction
                return
            pattern = shape.pattern if 0 <= shape.pattern <= 10 else 0
            stroke = self.settings[2] if marked else 0
            f.select_line_pattern(stroke if 0 <= stroke <= 10 else 0)
            for path in self.paths(shape):
                if shape.kind in LINES and len(path) == 5:
                    f.fill_pattern = 0
                    f.box(*path[0], *path[2], color)
                else:
                    f.fill_pattern = max(1, pattern) if shape.kind in CURVES and shape.fill == 1 else 0
                    f._stroke_shape(path, f.color(color), closed=bool(f.fill_pattern))
            if marked and self.settings[6]:
                size = max(0, self.settings[3])
                fill_index = self.settings[1]
                f.fill_pattern = fill_index if 0 <= fill_index <= 10 else 0
                for x, y in self.handles(shape):
                    f.box(x - size, y - size, x + size, y + size, color)
        finally:
            f.fill_pattern, f.line_pattern = fill, line

    def remap(self):
        if self.settings[17]:
            self.map()

    def map(self):
        f = self.flipper
        if f.terminal.graphics is not f.screen:
            return
        f.clear()
        if self.grid:
            # Work in screen space: even a very fine world grid visits each
            # screen pixel at most once.
            def positions(axis, size, spacing):
                scale, origin, direction = axis
                if not scale:
                    return ()
                lower, upper = sorted((float(origin), float(origin + scale)))
                first, last = ceil(lower / spacing), floor(upper / spacing)
                if last - first >= size:
                    return range(size)
                values = (round((i * spacing - float(origin)) * (size - 1) / float(scale))
                          for i in range(first, last + 1))
                return [size - 1 - v if direction < 0 else v for v in values]
            xs = positions(f.view.world_x, f.view.width, float(self.grid_x))
            ys = positions(f.view.world_y, f.view.height, float(self.grid_y))
            for y in ys:
                for x in xs:
                    f._draw(x, y, f.color(self.grid_color))
        for index, group in self.selected(0):
            layer = self.layers[index]
            if layer.status:
                for shape in group.shapes:
                    self.draw(shape, self.effective_color(layer, group, shape), group.marked)
        f.terminal.render_graphics()

    def set_grid(self, on, color=None, x=None, y=None):
        self.grid = bool(on)
        if color is not None:
            self.grid_color = int(color)
        if x is not None and x > 0:
            self.grid_x = x
        if y is not None and y > 0:
            self.grid_y = y

    def snap(self, x, y):
        pos = self.view_xy(x, y)
        best = self.settings[3] ** 2 + 1
        snapped = None
        mode = self.flipper.position.snap_mode
        for index, group in self.selected(0):
            if self.layers[index].status != 1:
                continue
            for shape in group.shapes:
                for path in self.paths(shape):
                    for a, b in zip(path, path[1:]):
                        near = projection(pos, a, b)
                        distance = (pos[0] - near[0]) ** 2 + (pos[1] - near[1]) ** 2
                        if distance < best:
                            best = distance
                            midpoint = ((a[0]+b[0])/2, (a[1]+b[1])/2)
                            point = (a, midpoint, b, near)[mode]
                            snapped = self.world_xy(*point)
        return snapped or self.grid_snap(x, y)

    def grid_snap(self, x, y):
        if self.grid:
            return tuple(floor(Decimal(v) / step + Decimal(".5")) * step
                         for v, step in ((x, self.grid_x), (y, self.grid_y)))

    def grid_point(self):
        f = self.flipper
        p = f.screen.pointer
        snapped = self.grid_snap(*self.mouse_world())
        if snapped is None or not f.in_view(f.view_handle, p.x, p.y):
            return 0
        self.move_pointer(*snapped)
        return 1

    def find_near(self, points_only=False):
        f = self.flipper
        if self.hot_view not in (-1, f.view_handle):
            return 0
        pointer = f.screen.pointer
        pos = pointer.x - f.view.x, pointer.y - f.view.y
        if not f._inside(*pos):
            return 0
        best = self.settings[3] ** 2 + 1
        found = None
        number = 0
        for index in sorted(self.layers):
            layer = self.layers[index]
            if not index or layer.status != 1:
                continue
            for group in layer.groups:
                number += 1
                for part, shape in enumerate(group.shapes):
                    anchors = shape.anchors()
                    if points_only:
                        candidates = []
                        for i, world in enumerate(anchors):
                            candidates.append((self.view_xy(*world), 2 * i + 1, i, world))
                            if i:
                                mid = tuple((Decimal(a) + b) / 2 for a, b in zip(world, anchors[i-1]))
                                candidates.append((self.view_xy(*mid), 2 * i, i, mid))
                    else:
                        candidates = [(projection(pos, a, b), 0, 0, None)
                                      for path in self.paths(shape) for a, b in zip(path, path[1:])]
                    for p, seq, vertex, world in candidates:
                        distance = (pos[0]-p[0])**2 + (pos[1]-p[1])**2
                        if distance < best:
                            best = distance
                            found = index, number, group, seq, part, vertex, world or self.world_xy(*p)
        if found is None:
            return 0
        (self.hot_layer, self.hot_number, self.hot, self.hot_seq, self.hot_shape,
         self.hot_vertex, self.hot_position) = found
        return self.hot_number

    def mark_window(self, mode, *coords):
        start, end = (coords[:2], coords[2:]) if len(coords) == 4 else (self.start, self.end)
        left, top, right, bottom = rectangle([self.view_xy(*start), self.view_xy(*end)])
        for index, group in self.selected(0):
            if self.layers[index].status != 1:
                continue
            paths = [path for shape in group.shapes for path in self.paths(shape)]
            if mode == 2:
                selected = all(left <= x <= right and top <= y <= bottom for path in paths for x, y in path)
            else:
                selected = any(segment_in_box(a, b, (left, top, right, bottom))
                               for path in paths for a, b in zip(path, path[1:]))
            if selected:
                group.marked = bool(mode)
        self.remap()

    def mark_snap(self, *coords):
        if len(coords) == 4:
            start, end = coords[:2], coords[2:]
        else:
            start = self.mouse_world()
            event, end = self.drawing_event()
            if event == "cancel":
                return
        for _, group in self.selected(1):
            for shape in group.shapes:
                shape.move(end[0] - start[0], end[1] - start[1])
        self.remap()

    def set_enter_flag(self, flag):
        self.enter_flag = int(flag)

    def drawing_event(self, preview=None):
        f = self.flipper
        while True:
            category = f.key_press()
            if preview is not None:
                preview(self.mouse_world())
            key = f.last_ascii or f.last_scan << 8
            mouse = f.last_mouse_flags if category in (4, 8, 64) else 0
            if key == self.settings[10]:
                return "cancel", self.mouse_world()
            if mouse & self.settings[9] or key == self.settings[11]:
                return "end", self.mouse_world()
            if mouse & self.settings[8] or key == self.settings[13]:
                if self.find_near(True):
                    self.move_pointer(*self.hot_position)
                else:
                    self.grid_point()
                return "point", self.mouse_world()
            if key == self.settings[16]:
                self.enter_flag = 1
                if f.enter_point is not None:
                    f.enter_point()
                if self.enter_flag == 0:
                    continue
                if self.enter_flag == 3:
                    return "cancel", self.mouse_world()
                if self.enter_flag == 2:
                    self.grid_point()
                return "entered", self.mouse_world()
            if mouse & self.settings[7] or key == self.settings[12]:
                return "point", self.mouse_world()
            if key == self.settings[14]:
                return "penup", self.mouse_world()
            if key == self.settings[15]:
                return "branch", self.mouse_world()

    def mouse_object(self, kind, color, fill, pattern, description=""):
        kind = int(kind)
        start = self.mouse_world()
        self.start = start
        f = self.flipper
        if kind == 20:
            fonts = f.fonts
            previous = fonts.current
            fonts.select(pattern)
            left, top = self.view_xy(*start)
            saved = f._view_image(f.view)
            try:
                text = fonts.get_edit(left, top, " " * 120, "", cancel_returns_none=True)
            finally:
                f._view_restore(f.view, saved)
                fonts.select(previous)
                f.terminal.render_graphics()
            if text is None:
                return 0
            points = [*start, 0, 2, 1, 1, 0, 1, text.rstrip()]
        else:
            points = self.mouse_geometry(kind, start, color)
            if points is None:
                return 0
            if kind in (4, 5):
                return 1
        if self.settings[19] and self.current and self.current in self.layers and (fill != -1 or kind == 20):
            return int(bool(self.add(kind, color, fill, pattern, points, description)))
        if fill != -1 or kind == 20:
            self.draw(Shape(kind, color, fill, pattern, description, points), color)
        return 1

    def mouse_geometry(self, kind, start, color):
        if kind not in (*LINES, 4, 5, *CURVES):
            return None
        f = self.flipper
        points = [*start, 1]
        original = saved = f._view_image(f.view)
        rx = ry = 0

        def update(end):
            nonlocal rx, ry
            f._view_restore(f.view, saved)
            x, y = self.view_xy(*points[-3:-1])
            ex, ey = self.view_xy(*end)
            ink = self.settings[4] if color < 0 else color
            if kind in (1, 4):
                f.box(x, y, ex, ey, ink)
            elif kind in CURVES:
                dx, dy = abs(end[0] - start[0]), abs(end[1] - start[1])
                rx, ry = (max(dx, dy),) * 2 if kind in (10, 12, 14, 16) else (dx, dy)
                self.radius = rx
                a, b = self.view_xy(start[0]+rx, start[1]+ry)
                f.oval(x, y, abs(a-x), abs(b-y), ink)
            else:
                f.line(x, y, ex, ey, ink)

        try:
            while True:
                event, end = self.drawing_event(update)
                if event == "cancel":
                    return None
                if kind in CURVES:
                    update(end)
                    if event == "entered":
                        continue
                    break
                if self.settings[18] and kind in (2, 3, 5):
                    x, y = points[-3:-1]
                    end = (end[0], y) if abs(end[0]-x) > abs(end[1]-y) else (x, end[1])
                if points[-3:-1] != list(end) or kind != 2:
                    points.extend((*end, {"penup": 0, "branch": 2}.get(event, 1)))
                self.end = end
                if kind != 2 or event == "end":
                    break
                self.start = end
                if event != "penup":
                    saved = f._view_image(f.view)
            if kind in CURVES:
                start_angle, extent = 0, 3600
                if kind >= 12:
                    dx, dy = end[0] - start[0], end[1] - start[1]
                    start_angle = round(degrees(atan2(float(dy), float(dx))) * 10) % 3600
                    event, point = self.drawing_event()
                    if event == "cancel":
                        return None
                    final = round(degrees(atan2(float(point[1]-start[1]), float(point[0]-start[0]))) * 10)
                    extent = (final - start_angle) % 3600
                return [*start, rx, ry, start_angle, extent]
            points[2] = len(points) // 3
            return points
        finally:
            f._view_restore(f.view, original)
            f.terminal.render_graphics()

    def move(self, point_only=False):
        group = self.hot
        if group is None:
            return
        start = self.hot_position if self.hot_seq else self.mouse_world()
        part, vertex = self.hot_shape, self.hot_vertex
        event, end = self.drawing_event()
        if event == "cancel":
            return
        if point_only:
            s = group.shapes[min(part, len(group.shapes)-1)]
            i = vertex * 3 if s.kind in LINES else 0
            s.data[i:i+2] = end
        else:
            for shape in group.shapes:
                shape.move(end[0]-start[0], end[1]-start[1])
        self.hot_position = end
        self.remap()

    def save(self, name):
        view = self.flipper.view
        sx, ox, dx = view.world_x
        sy, oy, dy = view.world_y
        count = self.layer_num()
        if not count:
            return 0
        layers = {i: self.layers[i] for i in range(1, count + 1)}
        try:
            path = data_path(FilePaths.native(name.strip()), "")
            atomic_write(path, write_drawing(layers, (sx, sy, ox, oy, dx, dy), self.bounds))
            return 1
        except (OSError, ValueError, StructError, OverflowError):
            return 0

    def read(self, name):
        try:
            path = data_path(FilePaths.native(name.strip()), "")
            world, layers = read_drawing(path.read_bytes())
        except (OSError, ValueError, StructError):
            return 0
        for i, layer in layers.items():
            if i in self.layers:
                self.layers[i].groups.extend(layer.groups)
            else:
                self.layers[i] = layer
                self.current = i
        self.flipper.set_world(*world)
        self.remap()
        return 1


def cad_call(method):
    def call(flipper, *args):
        return getattr(flipper.cad, method)(*args)
    return call


CAD_FUNCTIONS = {name: cad_call(method) for name, method in {
    "CAD_SETUP": "setup", "ENTER_FLAG": "set_enter_flag", "GRID_PNT": "grid_point",
    "GRID_SET": "set_grid", "HOT_COLOR": "color", "HOT_VIEW": "set_hot_view",
    "LAYER_CLOS": "layer_close", "LAYER_CNT": "layer_count", "LAYER_CURR": "layer_current",
    "LAYER_INFO": "layer_info", "LAYER_NUM": "layer_num", "LAYER_ON": "layer_on", "LAYER_OPEN": "layer_open",
    "MARK_BREAK": "split", "MARK_COMB": "combine", "MARK_SNAP": "mark_snap", "MARK_WIND": "mark_window",
    "MOV_TO_PNT": "move_pointer", "MS_OBJECT": "mouse_object", "OBJS_MAP": "map",
    "OBJS_READ": "read", "OBJS_SAVE": "save", "OBJ_ADD": "add", "OBJ_ARRPNT": "array_points",
    "OBJ_COPY": "copy", "OBJ_DELETE": "delete", "OBJ_EDIT": "edit", "OBJ_FIND": "find",
    "OBJ_FR_BUF": "from_buffer", "OBJ_HOT": "find_near", "OBJ_MOVE": "move",
    "OBJ_TO_BUF": "to_buffer",
}.items()}
CAD_FUNCTIONS.update({
    "OBJ_ARRSIZ": lambda f: len(f.cad.obj_array()), "OBJ_HOTPNT": lambda f: f.cad.find_near(True),
    "OBJ_MOVPNT": lambda f: f.cad.move(True), "HOT_MARKED": lambda f: int(bool(f.cad.hot and f.cad.hot.marked)),
    "HOT_LAYER": lambda f: f.cad.hot_layer, "HOT_NUMBER": lambda f: f.cad.hot_number,
    "HOT_SEQ": lambda f: f.cad.hot_seq, "HOT_X": lambda f: f.cad.hot_position[0],
    "HOT_Y": lambda f: f.cad.hot_position[1], "RET_STR_X": lambda f: f.cad.start[0],
    "RET_STR_Y": lambda f: f.cad.start[1], "RET_END_X": lambda f: f.cad.end[0],
    "RET_END_Y": lambda f: f.cad.end[1], "RET_RADIUS": lambda f: f.cad.radius,
})
