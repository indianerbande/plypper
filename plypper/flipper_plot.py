"""Flipper's data buffer, scaling, and chart rendering."""

from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import pairwise
from math import cos, radians, sin

from .dates import ClipperDate
from .flipper_curve import Curves
from .numeric import FormattedNumber, NUMERIC_TYPES, number_text


DATE_ORIGIN = ClipperDate.from_parts(1900, 1, 1)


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

    logarithmic: int = 0
    skip: int = 1
    space: int = 0

    def scale(self, values, nominal_steps, *, integer_steps=False, allow_log=True):
        if self.logarithmic and allow_log:
            positive = [Decimal(v) for v in values if v > 0]
            if self.manual:
                positive = [Decimal(v) for v in (self.minimum, self.maximum) if v > 0]
            low, high = min(positive, default=Decimal(1)), max(positive, default=Decimal(10))
            self.low = Decimal(10) ** low.adjusted()
            if low == self.low and low != 1:
                self.low /= 10
            self.high = Decimal(10) ** high.adjusted()
            if high > self.high or self.high <= self.low:
                self.high *= 10
            self.step, self.count = self.high.adjusted() - self.low.adjusted(), self.low
            return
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
        low, high, value = Decimal(self.low), Decimal(self.high), Decimal(value)
        if self.logarithmic and low > 0 and high > low:
            if value <= 0:
                return Decimal(2) if self.reverse else Decimal(-1)
            low, high, value = low.log10(), high.log10(), value.log10()
        padding = Decimal("0.5") * self.step if self.space and not self.logarithmic else 0
        fraction = (value - low + padding) / (high - low + 2 * padding or 1)
        return 1 - fraction if self.reverse else fraction

    def value_at(self, fraction):
        if self.reverse:
            fraction = 1 - fraction
        low, high = Decimal(self.low), Decimal(self.high)
        if self.logarithmic and low > 0 and high > low:
            return Decimal(10) ** (low.log10() + (high.log10() - low.log10()) * fraction)
        padding = Decimal("0.5") * self.step if self.space and not self.logarithmic else 0
        return low - padding + (high - low + 2 * padding) * fraction

    def marks(self):
        if self.logarithmic and self.low > 0:
            return (Decimal(10) ** i for i in range(Decimal(self.low).adjusted(), Decimal(self.high).adjusted() + 1))
        return (self.low + i * self.step for i in range(min(32, int(self.count)) + 1))


class Plot(Curves):
    def __init__(self, flipper):
        self.flipper = flipper
        self.numeric_bytes = 0
        self.text_bytes = 0
        self.columns = 0
        self.capacity = 0
        self.rows = []
        self.x_kind = 0
        self.labels = []
        self.label_bytes = 0
        self.limit = None
        self.rows_limit = None
        self.scale = None
        self.bounds = None
        self.slope = self.intercept = self.correlation = 0
        self.exponent = 0
        self.coefficients = []
        self.degree = self.r_squared = 0
        self.axes = [Axis(), Axis(), Axis()]
        self.mark_size = [200, 150]
        self.missing_style = 0
        self.reset()

    def reset(self):
        self.series_types = {}
        self.series_colors = {}
        self.series_patterns = {}
        self.series_styles = {}
        self.series_sides = {}
        self.legends = {}
        self.axes = [Axis(space=axis.space, skip=axis.skip) for axis in self.axes]
        self.draw_axes = self.axes
        self.area = (0, 0, 100, 100)
        self.frame = 1
        self.bar_width = Decimal("0.75")
        self.histogram = 0
        self.title = ""
        self.pie_colors = self.pie_styles = self.pie_explode = self.pie_rotation = 0
        self.pie_label = 10
        self.graph_colors = [15, 15, 15, 15, 15, -1, 0]
        self.title_font = self.label_font = self.scale_font = 1
        self.missing_type = self.missing_value = 0
        self.overlap = 1
        self.zero_line = 0
        self.spline_segment = self.poly_segment = 4

    def tuple_option(self, attribute, *values, references):
        options = getattr(self, attribute)
        for i, value in enumerate(values[:len(options)]):
            if i in references:
                if isinstance(value, NUMERIC_TYPES) or attribute == "mark_size":
                    references[i].assign(options[i])
            elif isinstance(value, NUMERIC_TYPES):
                options[i] = int(value)

    def series_style(self, column, value=None):
        column = int(column)
        if not 0 <= column <= self.columns:
            return None
        if value is not None and 0 <= value <= 10:
            self.series_styles[column] = int(value)
        return self.series_styles.get(column, column % 11 if column < self.columns else 0)

    def legend(self, column, text=None):
        column = int(column)
        if not 1 <= column < self.columns:
            return ""
        if isinstance(text, str) and len(text) <= 20:
            self.legends[column] = text
        return self.legends.get(column, "")

    def missing(self, row, column):
        value = row[column]
        if self.missing_type == 4:
            return self.missing_value in (value, self._chart_x(row[0]))
        if self.missing_type == 3:
            return value > self.missing_value
        if self.missing_type == 2:
            return value < self.missing_value
        return self.missing_type == 1 and value == self.missing_value

    def set_segment(self, which, value=None):
        if value is not None and value > 0:
            setattr(self, which, max(1, int(value)))

    def initialize(self, columns):
        columns = int(columns)
        if columns < 1:
            return
        self.columns = columns
        self.capacity = self.numeric_bytes // (8 * columns)
        self.rows.clear()
        self.x_kind = 0
        self.labels.clear()
        self.label_bytes = 0
        self.limit = self.scale = None
        self.bounds = None
        self.rows_limit = None

    def x_type(self):
        return self.x_kind

    def append(self, x, *values):
        if len(values) + 1 != self.columns or len(self.rows) >= self.capacity:
            return -1
        if (not isinstance(x, (*NUMERIC_TYPES, str, ClipperDate))
                or any(not isinstance(value, NUMERIC_TYPES) for value in values)):
            return -1
        xtype = 1 if isinstance(x, ClipperDate) else 2 if isinstance(x, str) else 0
        if self.rows and xtype != self.x_type():
            return -1
        if isinstance(x, str):
            size = len(x) + 1
            if self.label_bytes + size > self.text_bytes:
                return -1
            self.labels.append(x)
            self.label_bytes += size
            x = len(self.rows)
        elif isinstance(x, ClipperDate):
            x = self._chart_x(x)
        self.x_kind = xtype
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
            return value.julian - DATE_ORIGIN.julian
        if isinstance(value, str):
            return self.labels.index(value) if value in self.labels else 0
        return value

    def _text_label(self, index):
        index = int(index)
        return self.labels[index] if 0 <= index < len(self.labels) else ""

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
            setattr(settings, attribute, max(1, int(value)) if attribute == "skip" else value)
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

    def _stacked_series(self, series, row):
        previous = {}
        for column, mode, side in series:
            value = row[column]
            lower = previous.get(side, 0) if mode == 4 else 0
            if self.missing(row, column):
                yield column, mode, side, lower, None
                continue
            upper = lower + value
            if mode in (3, 4):
                previous[side] = upper
            yield column, mode, side, lower, upper

    def auto_scale(self, enabled=None, low=None, high=None):
        if enabled is not None:
            if enabled and low is not None and high is not None:
                self.limit = self._chart_x(low), self._chart_x(high)
            elif not enabled:
                self.limit = None
        rows = self._active_rows()
        series = self._series()
        y_values = {1: [], 2: []}
        for row in rows:
            for column, mode, side, _, upper in self._stacked_series(series, row):
                if upper is not None:
                    y_values[side].extend((row[column], upper))
        self.axes[0].scale([self._chart_x(row[0]) for row in rows
                            if self.missing_type != 4 or self._chart_x(row[0]) != self.missing_value], 10,
                           allow_log=self.x_type() == 0)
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
            if self.x_type():
                self.draw_axes[0].logarithmic = 0
            self._draw_axes(any(side == 2 for _, _, side in series), rows)
        if axis == 2:
            return
        self._draw_series(rows, series)

    def _draw_axes(self, right_axis, rows):
        flipper = self.flipper
        left, top, right, bottom = self.bounds
        ink = self.graph_colors[0]
        if self.graph_colors[6] >= 0:
            self._filled_box(left, top, right, bottom, self.graph_colors[6], 1)
        if self.frame:
            flipper.line(left, top, right, top, ink)
            flipper.line(right, top, right, bottom, ink)
        flipper.line(left, top, left, bottom, ink)
        flipper.line(left, bottom, right, bottom, ink)
        x_axis = self.draw_axes[0]
        if self.x_type() == 2:
            x_marks = [(row[0], self._text_label(row[0])) for row in rows]
        elif self.x_type() == 1:
            x_marks = []
            for value in x_axis.marks():
                day = DATE_ORIGIN.offset(value).unwrap()
                if day:
                    x_marks.append((value, f"{day.month:02}/{day.day:02}"))
        else:
            x_marks = [(value, None) for value in x_axis.marks()]
        last_right = -1
        alternate = False
        for index, (value, label) in enumerate(x_marks):
            x = self.coordinate(value)
            if not left <= x <= right:
                continue
            label_text = label if label is not None else self._axis_text(self.axes[0], value)
            text_width = self.flipper.fonts.length(self.scale_font, label_text)
            overlaps = x - text_width // 2 <= last_right
            display = index % self.axes[0].skip == 0 and (self.overlap or not overlaps)
            alternate = bool(overlaps and not alternate)
            if display:
                last_right = x + text_width // 2
            label_offset = 9 if alternate and self.overlap else 0
            self._draw_mark(self.axes[0], (x, bottom), (x, top), (x, bottom + 3),
                            (x, bottom + 5 + label_offset), value, label_text, justify=1, display=display)
        for side in range(1, 3 if right_axis else 2):
            settings = self.axes[side]
            start_x, opposite_x, direction = (left, right, -1) if side == 1 else (right, left, 1)
            for index, value in enumerate(settings.marks()):
                y = self.coordinate(value, vertical=True, side=side)
                if top <= y <= bottom:
                    self._draw_mark(settings, (start_x, y), (opposite_x, y), (start_x + 3 * direction, y),
                                    (start_x + 5 * direction, y - 4), value, justify=2 if side == 1 else 0,
                                    display=index % settings.skip == 0)
        self._label((left + right) // 2, max(0, top - 12), self.title, 1, self.title_font, self.graph_colors[4])
        self._label((left + right) // 2, bottom + 15, self.axes[0].label, 1, self.label_font, self.graph_colors[3])
        self._label(left, max(0, top - 8), self.axes[1].label, 0, self.label_font, self.graph_colors[3])
        if right_axis:
            self._label(right, max(0, top - 8), self.axes[2].label, 2, self.label_font, self.graph_colors[3])

    def _draw_mark(self, axis, start, grid, tick, label_position, value, label=None, *, justify, display=True):
        flipper = self.flipper
        ink = self.graph_colors[0]
        if axis.grid:
            previous = flipper.line_pattern
            try:
                flipper.select_line_pattern(axis.grid_pattern)
                flipper.line(*start, *grid, self.graph_colors[1])
            finally:
                flipper.line_pattern = previous
        if axis.ticks:
            flipper.line(*start, *tick, ink)
        if display and not axis.gone:
            self._label(*label_position, label if label is not None else self._axis_text(axis, value), justify)

    @staticmethod
    def _axis_text(axis, value):
        decimals = min(9, max(0, int(axis.decimals)))
        return number_text(value, int(axis.width) or None, decimals).strip()

    def _label(self, x, y, text, justify, handle=None, color=None):
        if not text:
            return
        fonts = self.flipper.fonts
        handle = handle or self.scale_font
        style = fonts.styles.get(handle, fonts.styles[1])
        width = fonts.length(handle if handle in fonts.styles else 1, text)
        x -= width * justify // 2
        position = fonts.position
        fonts._paint(x, y, text[:120], style, (self.graph_colors[2] if color is None else color, -1))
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
                if upper is None:
                    if self.missing_style:
                        values[column].append(None)
                    continue
                if mode == 3:
                    lower = self.zero_line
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
        flipper.fill_pattern = self.series_styles.get(column, 1)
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
                    if mode == 5:
                        self.mark(x, y, self.series_style(column), color)
                    else:
                        flipper.pixel(x, y, color)
                previous = point
        finally:
            flipper.line_pattern, flipper.fill_pattern = previous_pattern, previous_fill

    def _filled_box(self, left, top, right, bottom, color, pattern):
        flipper = self.flipper
        previous = flipper.fill_pattern
        try:
            flipper.select_pattern(pattern)
            flipper.box(left, top, right, bottom, color)
        finally:
            flipper.fill_pattern = previous

    def mark(self, x, y, style, color):
        style, x, y = int(style), int(x), int(y)
        if not 1 <= style <= 10:
            return
        flipper = self.flipper
        w = max(1, flipper.view.width // max(1, abs(self.mark_size[0])))
        h = max(1, flipper.view.height // max(1, abs(self.mark_size[1])))
        if style == 1:
            flipper.line(x-w, y, x+w, y, color)
            flipper.line(x, y-h, x, y+h, color)
        elif style == 6:
            flipper.line(x-w, y-h, x+w, y+h, color)
            flipper.line(x-w, y+h, x+w, y-h, color)
        else:
            shapes = {2: [0,-h, w,h, -w,h], 3: [0,-h, w,0, 0,h, -w,0],
                      4: [-w,-h, w,-h, w,h, -w,h], 5: [-w,-h, w,-h, 0,h]}
            vertices = shapes[style - 5 if style >= 7 else style]
            previous = flipper.fill_pattern
            try:
                flipper.fill_pattern = int(style >= 7)
                flipper.polyline(x, y, vertices + vertices[:2], color)
            finally:
                flipper.fill_pattern = previous

    def bar(self, first, last, position, style, color, percent, *, vertical):
        if self.bounds is None or not 0 <= style <= 10:
            return
        left, top, right, bottom = self.bounds
        length = right - left if vertical else bottom - top
        axis = self.draw_axes[0 if vertical else 1]
        ticks = max(1, axis.step if axis.logarithmic else axis.count)
        width = max(1, round(Decimal(length) * Decimal(percent) / ticks))
        start = int(position) - width // 2
        stop = start + width - 1
        if vertical:
            self._filled_box(start, first, stop, last, color, style)
        else:
            self._filled_box(first, start, last, stop, color, style)

    def scale_label(self, text, value, *, vertical):
        if self.bounds is None:
            return
        left, _, _, bottom = self.bounds
        if vertical:
            self._label(left - 5, self.coordinate(value, vertical=True) - 4, text, 2)
        else:
            self._label(self.coordinate(value), bottom + 5, text, 1)

    def add_scale(self, x, side, low, high, increment, color, align_old=None, align_new=None):
        if self.bounds is None or side not in (1, 2) or low == high:
            return
        left, top, right, bottom = self.bounds
        old = self.draw_axes[int(side)]
        settings = replace(old, manual=1, minimum=low, maximum=high, increment=increment)
        settings.scale([], 10)
        if align_old is not None and align_new is not None:
            offset = Decimal(align_new) - settings.value_at(old.fraction(align_old))
            settings.low += offset
            settings.high += offset
        self.axes[int(side)] = self.draw_axes[int(side)] = settings
        if side == 1:
            self.scale = (*self.scale[:2], settings.low, settings.high)
        self.flipper.line(x, top, x, bottom, color)
        direction = -1 if side == 1 else 1
        for value in settings.marks():
            y = self.coordinate(value, vertical=True, side=int(side))
            self.flipper.line(x, y, x + 3 * direction, y, color)
            self._label(x + 5 * direction, y - 4, self._axis_text(settings, value),
                        2 if side == 1 else 0, self.scale_font, color)

    def draw_legend(self, x, y, orientation=0, justify=0, alignment=0, frame=0, distance=0):
        items = [(i, text) for i, text in sorted(self.legends.items()) if text and i < self.columns]
        if not items:
            return
        flipper = self.flipper
        handle = self.scale_font if self.scale_font in flipper.fonts.styles else 1
        style = flipper.fonts.styles[handle]
        height = style.y_units(style.font.height)
        lengths = [18 + flipper.fonts.length(handle, text) for _, text in items]
        gap = int(distance) + 4
        width = max(lengths) if orientation else sum(lengths) + gap * (len(items) - 1)
        total_height = height * len(items) + gap * (len(items) - 1) if orientation else height
        x, y = int(x) - width * int(justify) // 2, int(y) - total_height * int(alignment) // 2
        if frame > 0:
            bounds = (x - frame, y - frame, x + width + frame, y + total_height + frame)
            if self.graph_colors[5] >= 0:
                self._filled_box(*bounds, self.graph_colors[5], 1)
            self._filled_box(*bounds, self.graph_colors[0], 0)
        for (column, text), length in zip(items, lengths):
            color = self.color(column)
            mid = y + height // 2
            mode = self.type(column)
            if mode == 5:
                self.mark(x + 6, mid, self.series_style(column), color)
            elif mode in (2, 3, 4):
                self._filled_box(x, mid - 2, x+12, mid+2, color, self.series_style(column))
            else:
                previous = flipper.line_pattern
                try:
                    flipper.select_line_pattern(self.series_pattern(column))
                    flipper.line(x, mid, x + 12, mid, color)
                finally:
                    flipper.line_pattern = previous
            self._label(x + 18, y, text, 0)
            if orientation:
                y += height + gap
            else:
                x += length + gap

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
        if not 1 <= column < self.columns:
            return
        rows = self._active_rows()
        if self.missing_type:
            # DOS scans consecutive buffer slots for the mask, separately from
            # the X/Y pairs used for the regression (verified with two Y columns).
            slots = [self._chart_x(value) if i == 0 else value for row in self.rows for i, value in enumerate(row)]
            start = column * self.columns
            markers = iter(slots[start:])
            selected = {id(row) for row in self.rows if not self.missing([row[0], next(markers, 0)], 1)}
            rows = [row for row in rows if id(row) in selected]
        if len(rows) < 2:
            return
        samples = [(Decimal(self._chart_x(row[0])), Decimal(row[column])) for row in rows]
        x_log, y_log = self.axes[0].logarithmic, self.axes[self.series_side(column)].logarithmic
        if x_log or y_log:
            if any((x_log and x <= 0) or (y_log and y <= 0) for x, y in samples):
                return
            samples = [(x.log10() if x_log else x, y.log10() if y_log else y) for x, y in samples]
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
        self.slope = FormattedNumber(self.slope, 2)
        self.intercept = FormattedNumber(self.intercept, 2)
        self.correlation = FormattedNumber(self.correlation, 2)
        if show:
            self._draw_regression(column)

    def _draw_regression(self, column):
        if self.bounds is None:
            self.draw(2)
        if self.bounds is None:
            return
        side = self.series_sides.get(column, 1)
        x_axis, y_axis = self.draw_axes[0], self.draw_axes[side]
        x_log, y_log = self.axes[0].logarithmic, self.axes[side].logarithmic
        low, high = Decimal(x_axis.low), Decimal(x_axis.high)
        bottom, top = Decimal(y_axis.low), Decimal(y_axis.high)
        if x_log:
            if low <= 0:
                return
            low, high = low.log10(), high.log10()
        if y_log:
            if bottom <= 0:
                return
            bottom, top = bottom.log10(), top.log10()
        if self.slope:
            x1, x2 = sorted(((bottom - self.intercept) / self.slope, (top - self.intercept) / self.slope))
            low, high = max(low, x1), min(high, x2)
        elif not bottom <= self.intercept <= top:
            return
        if low <= high:
            points = []
            for x in (low, high):
                y = self.slope * x + self.intercept
                px = self.coordinate(Decimal(10) ** x if x_log else x)
                py = self.coordinate(Decimal(10) ** y if y_log else y, vertical=True, side=side)
                points.extend((px, py))
            self.flipper.line(*points, self.flipper.colors[self.color(column)])

    def scientific(self, value):
        value = Decimal(value)
        self.exponent = value.adjusted() if value else 0
        return FormattedNumber(value.scaleb(-self.exponent), 2)

    def pie(self, column, x=50, y=50, radius=16):
        column = int(column)
        if not 1 <= column < self.columns:
            return
        rows = [row for row in self._active_rows() if row[column] > 0 and not self.missing(row, column)]
        if not rows:
            return
        flipper = self.flipper
        flipper.fullscreen()
        total = sum(row[column] for row in rows)
        center = (flipper.view.width * x // 100, flipper.view.height * y // 100)
        radius = max(1, int(radius * flipper.view.width / 100))
        y_radius = max(1, round(radius * float(flipper.aspect)))
        self._label(center[0], max(0, center[1] - y_radius - 15), self.title, 1, self.title_font, self.graph_colors[4])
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
                if self.x_type() == 2:
                    x = cx + round((radius + self.pie_label) * cos(middle))
                    y = cy - round((y_radius + self.pie_label) * sin(middle))
                    self._label(x, y, self._text_label(row[0]), 1, self.label_font, self.graph_colors[3])
                start = end
        finally:
            flipper.fill_pattern = previous_fill

    @staticmethod
    def _pie_value(row, column, default):
        return int(row[column]) if 0 < column < len(row) else default


def plot_method(name, *prefix, **options):
    def call(flipper, *args, **kwargs):
        return getattr(flipper.plot, name)(*prefix, *args, **options, **kwargs)
    return call


CHART_FUNCTIONS = {
    "FLP_RESET": plot_method("reset"),
    "GRF_COLORS": plot_method("tuple_option", "graph_colors"),
    "MARK_SIZE": plot_method("tuple_option", "mark_size"),
    "SET_G_FONT": plot_method("option", "title_font"),
    "SET_L_FONT": plot_method("option", "label_font"),
    "SET_S_FONT": plot_method("option", "scale_font"),
    "SET_MISS": plot_method("option", "missing_type"),
    "SET_MSTYLE": plot_method("option", "missing_style"),
    "SET_MVALUE": plot_method("option", "missing_value"),
    "SET_OLAP": plot_method("option", "overlap"),
    "SET_STYLE": plot_method("series_style"),
    "SET_ZLINE": plot_method("option", "zero_line"),
    "SET_XSKIP": plot_method("axis_option", "skip", 0),
    "SET_XSPACE": plot_method("axis_option", "space", 0),
    "SET_XLOG": plot_method("axis_option", "logarithmic", 0),
    "SET_YLOG": lambda flipper, value=None, side=1: flipper.plot.axis_option("logarithmic", side, value),
    "SET_YSKIP": lambda flipper, value=None, side=1: flipper.plot.axis_option("skip", side, value),
    "SET_YSPACE": lambda flipper, value=None, side=1: flipper.plot.axis_option("space", side, value),
    "ADD_YSCALE": plot_method("add_scale"),
    "HORZ_BAR": plot_method("bar", vertical=False),
    "VERT_BAR": plot_method("bar", vertical=True),
    "SAY_MARK": plot_method("mark"),
    "X_SCALE": plot_method("scale_label", vertical=False),
    "Y_SCALE": plot_method("scale_label", vertical=True),
    "LEGEND_SET": plot_method("legend"),
    "LEGEND_SAY": plot_method("draw_legend"),
    "POLY_FIT": plot_method("fit_polynomial"),
    "POLY_PLOT": plot_method("draw_polynomial"),
    "POLY_SEG": plot_method("set_segment", "poly_segment"),
    "RET_BCOEF": plot_method("coefficient"),
    "RET_DF": lambda flipper: flipper.plot.degree,
    "RET_R2": lambda flipper: FormattedNumber(flipper.plot.r_squared, 2),
    "SPLINE": plot_method("spline"),
    "SPLINE_SEG": plot_method("set_segment", "spline_segment"),
}
