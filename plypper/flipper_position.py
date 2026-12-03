"""Flipper's mouse position readout and host digitizer mapping."""

from math import ceil, log10

from .terminal import GraphicsPointer


class Position:
    def __init__(self, flipper):
        self.flipper = flipper
        self.origin = None
        self.absolute = False
        self.width, self.decimals = 5, 1
        self.row, self.column, self.font = 0, 0, 1
        self.colors = (7, 0)
        self.regions = {}
        self.snap_view = None
        self.snap_mode = 3
        self.tablet_absolute = False
        self.tablet_bounds = None
        self.last_sample = None

    def reference(self, x=None, y=None, *, references):
        if references:
            for index, value in enumerate(self.origin or (0, 0)):
                if index in references:
                    references[index].assign(value)
        else:
            self.origin = None if x is None or y is None else (x, y)

    def size(self, width=None, decimals=None, *, references):
        if references:
            for index, value in enumerate((self.width, self.decimals)):
                if index in references:
                    references[index].assign(value)
        elif width is None:
            view = self.flipper.view
            scales = abs(view.world_x[0]), abs(view.world_y[0])
            density = max((n / scale for n, scale in zip((view.width, view.height), scales) if scale), default=1)
            self.decimals = ceil(log10(density))
            digits = max(1, ceil(log10(max(1, *scales))))
            self.width = digits + 1 + max(0, self.decimals) + int(self.decimals > 0)
        else:
            self.width = max(1, min(64, int(width)))
            self.decimals = max(0, min(self.width, int(decimals or 0)))

    def coordinate(self, vertical):
        f = self.flipper
        pointer = f.screen.pointer
        value = (f.absolute_y(pointer.y - f.view.y, 0) if vertical else
                 f.absolute_x(pointer.x - f.view.x, 0))
        if self.origin is not None:
            value -= self.origin[vertical]
        return abs(value) if self.absolute else value

    def enable(self, enabled, region=None, snap=None):
        region = self.flipper.input.region if region is None else int(region)
        previous = self.regions.get(region, (False, False))
        self.regions[region] = bool(enabled), previous[1] if snap is None else bool(snap)
        self.display()

    def attr(self, row, column, handle):
        self.row, self.column, self.font = map(int, (row, column, handle))

    def display(self):
        f = self.flipper
        if not self.regions.get(f.input.region, (False, False))[0]:
            return
        coords = [f"{self.coordinate(axis):{self.width}.{max(0, self.decimals)}f}" for axis in (False, True)]
        position = f.fonts.position
        f.fonts.fixed(self.row, self.column, self.font, *self.colors, ",".join(coords), references={})
        f.fonts.position = position

    def snap(self, pointer, region):
        f = self.flipper
        if self.snap_view != f.view_handle or not self.regions.get(region, (False, False))[1]:
            return pointer
        point = f.cad.snap(f.absolute_x(pointer.x - f.view.x, 0), f.absolute_y(pointer.y - f.view.y, 0))
        if point is None:
            return pointer
        return GraphicsPointer(f.view.x + f.at_x(point[0], 0), f.view.y + f.at_y(point[1], 0), pointer.buttons)

    def snap_setting(self, mode=None):
        if mode in (0, 1, 2, 3):
            self.snap_mode = int(mode)
        return self.snap_mode

    def tablet_mode(self, absolute, reset):
        self.tablet_absolute = bool(absolute)
        self.last_sample = None
        if reset:
            self.tablet_bounds = None

    def tablet_size(self, left, bottom, right, top):
        if left < right and bottom < top:
            self.tablet_bounds = left, bottom, right, top
            self.last_sample = None

    def tablet_pointer(self, sample):
        if not isinstance(sample, dict):
            return None
        x, y, xmax, ymax, buttons = (sample.get(key) for key in ("x", "y", "maxX", "maxY", "buttons"))
        if any(type(n) is not int for n in (x, y, xmax, ymax, buttons)) or not 0 <= buttons <= 7:
            return None
        left, bottom, right, top = self.tablet_bounds or (0, 0, xmax, ymax)
        if right <= left or top <= bottom or not (left <= x <= right and bottom <= y <= top):
            self.last_sample = None
            return None
        screen = self.flipper.screen
        px = (x - left) * (screen.width - 1) / (right - left)
        py = (top - y) * (screen.height - 1) / (top - bottom)
        if self.tablet_absolute:
            return GraphicsPointer(round(px), round(py), buttons)
        if self.last_sample is None:
            self.last_sample = px, py, screen.pointer.x, screen.pointer.y
        last_x, last_y, accumulated_x, accumulated_y = self.last_sample
        accumulated_x = min(screen.width - 1, max(0, accumulated_x + px - last_x))
        accumulated_y = min(screen.height - 1, max(0, accumulated_y + py - last_y))
        self.last_sample = px, py, accumulated_x, accumulated_y
        return GraphicsPointer(round(accumulated_x), round(accumulated_y), buttons)
