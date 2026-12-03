"""Flipper's data buffer, scaling, and chart rendering."""

from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import pairwise
from math import cos, radians, sin

from .dates import ClipperDate
from .numeric import NUMERIC_TYPES, number_text


@dataclass
class Axis:
    manual: int = 0
    minimum: object = 0
    maximum: object = 0
    increment: object = 0
    decimals: int = 0
    width: int = 0
    ticks: int = 1
    gone: int = 0
    reverse: int = 0
    grid: int = 0
    grid_pattern: int = 0
    label: str = ""
    low: object = 0
    high: object = 0
    step: object = 0
    count: int = 0

    def scale(self, values, nominal_steps, *, integer_steps=False):
        if self.manual:
            low, high = sorted((self.minimum, self.maximum))
        else:
            low, high = min(values, default=0), max(values, default=0)
        default = (Decimal(high) - Decimal(low)) / nominal_steps
        if integer_steps:
            default = max(1, round(default))
        self.low, self.high = low, high
        self.step = self.increment if self.manual and self.increment > 0 else default
        self.count = max(0, round((high - low) / self.step)) if self.step else 0

    def fraction(self, value):
        fraction = (Decimal(value) - Decimal(self.low)) / (Decimal(self.high) - Decimal(self.low) or 1)
        return 1 - fraction if self.reverse else fraction

    def value_at(self, fraction):
        if self.reverse:
            fraction = 1 - fraction
        return self.low + (self.high - self.low) * fraction

    def marks(self):
        return (self.low + i * self.step for i in range(min(32, self.count) + 1))


class Plot:
    def __init__(self, flipper):
        self.flipper = flipper
        self.numeric_bytes = 0
        self.text_bytes = 0
        self.columns = 0
        self.capacity = 0
        self.rows = []
        self.labels = {}
        self.label_bytes = 0
        self.series_types = {}
        self.series_colors = {}
        self.series_patterns = {}
        self.series_sides = {}
        self.limit = None
        self.rows_limit = None
        self.scale = None
        self.bounds = None
        self.axes = [Axis(), Axis(), Axis()]
        self.draw_axes = self.axes
        self.area = (0, 0, 100, 100)
        self.frame = 1
        self.bar_width = Decimal("0.75")
        self.histogram = 0
        self.title = ""
        self.pie_colors = self.pie_styles = self.pie_explode = self.pie_rotation = 0
        self.pie_label = 10
        self.slope = self.intercept = self.correlation = 0
        self.exponent = 0

    def initialize(self, columns):
        columns = int(columns)
        if columns < 1:
            return
        self.columns = columns
        self.capacity = self.numeric_bytes // (8 * columns)
        self.rows.clear()
        self.labels.clear()
        self.label_bytes = 0
        self.limit = self.scale = None
        self.bounds = None
        self.rows_limit = None

    def x_type(self):
        if not self.rows:
            return 0
        x = self.rows[0][0]
        if isinstance(x, ClipperDate):
            return 1
        return 2 if isinstance(x, str) else 0

    def append(self, x, *values):
        if len(values) + 1 != self.columns or len(self.rows) >= self.capacity:
            return -1
        if (not isinstance(x, (*NUMERIC_TYPES, str, ClipperDate))
                or any(not isinstance(value, NUMERIC_TYPES) for value in values)):
            return -1
        xtype = 1 if isinstance(x, ClipperDate) else 2 if isinstance(x, str) else 0
        if self.rows and xtype != self.x_type():
            return -1
        if isinstance(x, str) and x not in self.labels:
            size = len(x) + 1
            if self.label_bytes + size > self.text_bytes:
                return -1
            self.labels[x] = len(self.labels) + 1
            self.label_bytes += size
        self.rows.append([x, *values])
        return len(self.rows)

    def value(self, row, column, value=None):
        row, column = int(row), int(column)
        if not 1 <= row <= len(self.rows) or not 0 <= column < self.columns:
            return None
        data = self.rows[row - 1]
        if isinstance(data[column], NUMERIC_TYPES) and isinstance(value, NUMERIC_TYPES):
            data[column] = value
        return data[column]

    def _chart_x(self, value):
        if isinstance(value, ClipperDate):
            return value.julian
        if isinstance(value, str):
            return self.labels.get(value, 0)
        return value

    def statistics(self, column, operation):
        column = int(column)
        if not 0 <= column < self.columns or not self.rows:
            return 0
        if column == 0:
            return operation(self._chart_x(row[0]) for row in self.rows)
        return operation(row[column] for row in self.rows)

    def type(self, column, graph_type=None):
        column = int(column)
        if column == 0:
            return self.x_type()
        if graph_type is not None:
            self.series_types[column] = int(graph_type)
        return self.series_types.get(column, 0)

    def color(self, column, color=None):
        column = int(column)
        if color is not None:
            self.series_colors[column] = int(color) & 15
        return self.series_colors.get(column, (15 - column) % 16)

    def series_option(self, options, column, default, value=None):
        column = int(column)
        if value is not None:
            options[column] = int(value)
        return options.get(column, default)

    def series_side(self, column, side=None):
        if side is not None and side not in (1, 2):
            return self.series_sides.get(int(column), 1)
        return self.series_option(self.series_sides, column, 1, side)

    def series_pattern(self, column, pattern=None):
        if pattern is not None and not 0 <= pattern <= 10:
            return self.series_patterns.get(int(column), 0)
        return self.series_option(self.series_patterns, column, 0, pattern)

    def axis_option(self, attribute, axis, value=None):
        if axis not in (0, 1, 2):
            return 0
        settings = self.axes[int(axis)]
        if value is not None:
            setattr(settings, attribute, value)
        return getattr(settings, attribute)

    def option(self, attribute, value=None):
        if value is not None:
            setattr(self, attribute, value)
        return getattr(self, attribute)

    def set_bar_width(self, value=None):
        if value is not None:
            self.bar_width = value if Decimal("0.1") <= value <= 1 else Decimal("0.75")
        return self.bar_width

    def set_grid(self, axis, enabled=None, pattern=None):
        if axis not in (0, 1, 2):
            return 0
        settings = self.axes[int(axis)]
        if enabled is not None:
            settings.grid = int(enabled)
        if pattern is not None and 0 <= pattern <= 10:
            settings.grid_pattern = int(pattern)
        return settings.grid

    def set_area(self, *values, references):
        area = list(self.area)
        for i, value in enumerate(values):
            if i in references:
                references[i].assign(area[i])
            elif value is not None:
                area[i] = max(0, min(100, int(value)))
        self.area = tuple(area)

    def buffer_limit(self, start=None, end=None, *, references):
        if references:
            first, last = self.rows_limit if self.rows_limit else (1, len(self.rows))
            for index, value in enumerate((first, last)):
                if index in references:
                    references[index].assign(value)
            return
        self.rows_limit = None if start is None else (max(1, int(start)), int(end) if end is not None else len(self.rows))

    def _active_rows(self):
        rows = self.rows
        if self.rows_limit is not None:
            first, last = self.rows_limit
            rows = rows[first - 1:max(0, last)]
        if self.limit is None:
            return rows
        low, high = self.limit
        return [row for row in rows if low <= self._chart_x(row[0]) <= high]

    def _series(self):
        return [(column, self.type(column), self.series_sides.get(column, 1))
                for column in range(1, self.columns) if self.type(column)]

    @staticmethod
    def _stacked_series(series, row):
        previous = {}
        for column, mode, side in series:
            value = row[column]
            lower = previous.get(side, 0) if mode == 4 else 0
            upper = lower + value
            if mode in (3, 4):
                previous[side] = upper
            yield column, mode, side, lower, upper

    def auto_scale(self, enabled=None, low=None, high=None):
        if enabled is not None:
            if enabled and low is not None and high is not None:
                self.limit = low, high
            elif not enabled:
                self.limit = None
        rows = self._active_rows()
        series = self._series()
        y_values = {1: [], 2: []}
        for row in rows:
            for column, mode, side, _, upper in self._stacked_series(series, row):
                y_values[side].extend((row[column], upper))
        self.axes[0].scale([self._chart_x(row[0]) for row in rows], 10)
        for side in (1, 2):
            self.axes[side].scale(y_values[side], 10, integer_steps=True)
        self.scale = self.axes[0].low, self.axes[0].high, self.axes[1].low, self.axes[1].high

    def scale_value(self, index):
        return self.scale[index] if self.scale is not None else 0

    def coordinate(self, value, *, vertical=False, side=1):
        if self.bounds is None:
            return 0
        left, top, right, bottom = self.bounds
        if vertical:
            return bottom - round(self.draw_axes[side].fraction(value) * (bottom - top))
        return left + round(self.draw_axes[0].fraction(self._chart_x(value)) * (right - left))

    def from_pixel(self, pixel, *, vertical=False):
        if self.bounds is None:
            return 0
        left, top, right, bottom = self.bounds
        if vertical:
            return self.draw_axes[1].value_at(Decimal(bottom - pixel) / max(1, bottom - top))
        return self.draw_axes[0].value_at(Decimal(pixel - left) / max(1, right - left))

    def draw(self, axis=0):
        if axis not in (0, 1, 2):
            raise ValueError("PLOT requires axis mode 0, 1 or 2")
        series = self._series()
        if any(graph_type not in range(1, 6) for _, graph_type, _ in series):
            raise ValueError("PLOT requires a line, area, bar, stacked bar or point series")
        flipper = self.flipper
        flipper.fullscreen()
        rows = self._active_rows()
        if not rows:
            return
        use_previous = axis == 1 and self.bounds is not None
        if not use_previous:
            self.auto_scale()
            x1, y1, x2, y2 = self.area
            width, height = flipper.view.width, flipper.view.height
            start_x, end_x = sorted((round(width * x1 / 100), round(width * x2 / 100)))
            start_y, end_y = sorted((round(height * y1 / 100), round(height * y2 / 100)))
            left = start_x + (end_x - start_x) // 10
            right = start_x + (end_x - start_x) * 9 // 10
            top = start_y + (end_y - start_y) // 10
            bottom = start_y + (end_y - start_y) * 9 // 10
            self.bounds = left, top, right, bottom
            self.draw_axes = [replace(settings) for settings in self.axes]
            self._draw_axes(any(side == 2 for _, _, side in series), rows)
        if axis == 2:
            return
        self._draw_series(rows, series)

    def _draw_axes(self, right_axis, rows):
        flipper = self.flipper
        left, top, right, bottom = self.bounds
        ink = flipper.colors[15]
        if self.frame:
            flipper.line(left, top, right, top, ink)
            flipper.line(right, top, right, bottom, ink)
        flipper.line(left, top, left, bottom, ink)
        flipper.line(left, bottom, right, bottom, ink)
        x_marks = ([(self._chart_x(label), label) for label in dict.fromkeys(row[0] for row in rows)]
                   if self.x_type() == 2 else [(value, None) for value in self.axes[0].marks()])
        for value, label in x_marks:
            x = self.coordinate(value)
            if not left <= x <= right:
                continue
            self._draw_mark(self.axes[0], (x, bottom), (x, top), (x, bottom + 3),
                            (x, bottom + 5), value, label, justify=1)
        for side in range(1, 3 if right_axis else 2):
            settings = self.axes[side]
            start_x, opposite_x, direction = (left, right, -1) if side == 1 else (right, left, 1)
            for value in settings.marks():
                y = self.coordinate(value, vertical=True, side=side)
                if top <= y <= bottom:
                    self._draw_mark(settings, (start_x, y), (opposite_x, y), (start_x + 3 * direction, y),
                                    (start_x + 5 * direction, y - 4), value, justify=2 if side == 1 else 0)
        self._label((left + right) // 2, max(0, top - 12), self.title, 1)
        self._label((left + right) // 2, bottom + 15, self.axes[0].label, 1)
        self._label(left, max(0, top - 8), self.axes[1].label, 0)
        if right_axis:
            self._label(right, max(0, top - 8), self.axes[2].label, 2)

    def _draw_mark(self, axis, start, grid, tick, label_position, value, label=None, *, justify):
        flipper = self.flipper
        ink = flipper.colors[15]
        if axis.grid:
            previous = flipper.line_pattern
            try:
                flipper.select_line_pattern(axis.grid_pattern)
                flipper.line(*start, *grid, ink)
            finally:
                flipper.line_pattern = previous
        if axis.ticks:
            flipper.line(*start, *tick, ink)
        if not axis.gone:
            decimals = min(9, max(0, int(axis.decimals)))
            label = label if label is not None else number_text(value, int(axis.width) or None, decimals).strip()
            self._label(*label_position, label, justify)

    def _label(self, x, y, text, justify):
        if not text:
            return
        fonts = self.flipper.fonts
        style = fonts.styles[1]
        x -= (0, len(text) * 4, len(text) * 8)[justify]
        position = fonts.position
        fonts._paint(x, y, text[:120], style, (self.flipper.colors[15], -1), fixed=True)
        fonts.position = position

    def _draw_series(self, rows, series):
        left, top, right, bottom = self.bounds
        screen_positions = sorted({self.coordinate(row[0]) for row in rows})
        spacing = min((b - a for a, b in pairwise(screen_positions)), default=right - left)
        bar_width = max(1, round(spacing * (1 if self.histogram else self.bar_width)))
        values = {column: [] for column, _, _ in series}
        for row in rows:
            x = self.coordinate(row[0])
            for column, mode, side, lower, upper in self._stacked_series(series, row):
                y = self.coordinate(upper, vertical=True, side=side)
                base = min(bottom, max(top, self.coordinate(lower, vertical=True, side=side)))
                if mode in (3, 4):
                    y = max(top, min(bottom, y))
                values[column].append((x, y, base) if left <= x <= right and top <= y <= bottom else None)
        for column, mode, _ in series:
            self._draw_column(column, mode, values[column], bar_width)

    def _draw_column(self, column, mode, points, bar_width):
        flipper = self.flipper
        color = flipper.colors[self.color(column)]
        left, _, right, _ = self.bounds
        previous = None
        previous_pattern, previous_fill = flipper.line_pattern, flipper.fill_pattern
        flipper.select_line_pattern(self.series_patterns.get(column, 0))
        flipper.fill_pattern = 1
        try:
            for point in points:
                if point is None:
                    previous = None
                    continue
                x, y, base = point
                if mode == 1 and previous is not None:
                    flipper.line(previous[0], previous[1], x, y, color)
                elif mode == 2 and previous is not None:
                    px, py, previous_base = previous
                    flipper.polyline(0, 0, [px, previous_base, px, py, x, y, x, base], color)
                elif mode in (3, 4):
                    bar_left = max(left, x - bar_width // 2)
                    bar_right = min(right, x + (bar_width - 1) // 2)
                    flipper.box(bar_left, base, bar_right, y, color)
                else:
                    flipper.pixel(x, y, color)
                previous = point
        finally:
            flipper.line_pattern, flipper.fill_pattern = previous_pattern, previous_fill

    def reference_line(self, value, color=None, *, vertical=False):
        if self.bounds is None:
            return
        flipper = self.flipper
        color = flipper.colors[15] if color is None else color
        left, top, right, bottom = self.bounds
        if vertical:
            x = self.coordinate(value)
            if left <= x <= right:
                flipper.line(x, top, x, bottom, color)
        else:
            y = self.coordinate(value, vertical=True)
            if top <= y <= bottom:
                flipper.line(left, y, right, y, color)

    def regress(self, column, show=1):
        column = int(column)
        self.slope = self.intercept = self.correlation = 0
        rows = self._active_rows()
        if not 1 <= column < self.columns or len(rows) < 2:
            return
        samples = [(Decimal(self._chart_x(row[0])), Decimal(row[column])) for row in rows]
        mean_x = sum(x for x, _ in samples) / len(samples)
        mean_y = sum(y for _, y in samples) / len(samples)
        x_variance = sum((x - mean_x) ** 2 for x, _ in samples)
        y_variance = sum((y - mean_y) ** 2 for _, y in samples)
        covariance = sum((x - mean_x) * (y - mean_y) for x, y in samples)
        if x_variance:
            self.slope = covariance / x_variance
        self.intercept = mean_y - self.slope * mean_x
        if x_variance and y_variance:
            self.correlation = covariance / (x_variance * y_variance).sqrt()
        if show:
            self._draw_regression(column)

    def _draw_regression(self, column):
        if self.bounds is None:
            self.draw(2)
        if self.bounds is None:
            return
        side = self.series_sides.get(column, 1)
        x_axis, y_axis = self.draw_axes[0], self.draw_axes[side]
        low, high = x_axis.low, x_axis.high
        if self.slope:
            x1, x2 = sorted(((y_axis.low - self.intercept) / self.slope,
                             (y_axis.high - self.intercept) / self.slope))
            low, high = max(low, x1), min(high, x2)
        elif not y_axis.low <= self.intercept <= y_axis.high:
            return
        if low <= high:
            first = self.coordinate(low), self.coordinate(self.slope * low + self.intercept,
                                                           vertical=True, side=side)
            last = self.coordinate(high), self.coordinate(self.slope * high + self.intercept,
                                                           vertical=True, side=side)
            self.flipper.line(*first, *last, self.flipper.colors[self.color(column)])

    def scientific(self, value):
        value = Decimal(value)
        self.exponent = value.adjusted() if value else 0
        return value.scaleb(-self.exponent)

    def pie(self, column, x=50, y=50, radius=16):
        column = int(column)
        if not 1 <= column < self.columns:
            return
        rows = [row for row in self._active_rows() if row[column] > 0]
        if not rows:
            return
        flipper = self.flipper
        flipper.fullscreen()
        total = sum(row[column] for row in rows)
        center = (flipper.view.width * x // 100, flipper.view.height * y // 100)
        radius = max(1, int(radius * flipper.view.width / 100))
        y_radius = max(1, round(radius * float(flipper.aspect)))
        start = -int(self.pie_rotation)
        previous_fill = flipper.fill_pattern
        cumulative = 0
        try:
            for index, row in enumerate(rows):
                cumulative += row[column]
                end = -int(self.pie_rotation) + round(3600 * cumulative / total)
                middle = radians((start + end) / 20)
                offset = self._pie_value(row, self.pie_explode, 0)
                cx = center[0] + round(offset * cos(middle))
                cy = center[1] - round(offset * sin(middle))
                color = self._pie_value(row, self.pie_colors, index % 15 + 1)
                flipper.select_pattern(self._pie_value(row, self.pie_styles, 1) % 11)
                flipper.oval_arc(cx, cy, radius, y_radius, start, end - start, color, sector=True)
                if isinstance(row[0], str):
                    x = cx + round((radius + self.pie_label) * cos(middle))
                    y = cy - round((y_radius + self.pie_label) * sin(middle))
                    self._label(x, y, row[0], 1)
                start = end
        finally:
            flipper.fill_pattern = previous_fill

    @staticmethod
    def _pie_value(row, column, default):
        return int(row[column]) if 0 < column < len(row) else default
