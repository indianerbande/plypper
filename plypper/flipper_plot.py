"""Flipper's data buffer and the host's line and point chart profile."""

from .dates import ClipperDate
from .numeric import NUMERIC_TYPES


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
        self.limit = None
        self.scale = None
        self.bounds = None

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

    def _active_rows(self):
        if self.limit is None:
            return self.rows
        low, high = self.limit
        return [row for row in self.rows if low <= self._chart_x(row[0]) <= high]

    def auto_scale(self, enabled=None, low=None, high=None):
        if enabled is not None:
            if enabled and low is not None and high is not None:
                self.limit = low, high
            elif not enabled:
                self.limit = None
        rows = self._active_rows()
        series = [column for column in range(1, self.columns) if self.type(column)]
        x_values = [self._chart_x(row[0]) for row in rows] or [0]
        y_values = [row[column] for row in rows for column in series] or [0]
        self.scale = min(x_values), max(x_values), min(y_values), max(y_values)

    def scale_value(self, index):
        return self.scale[index] if self.scale is not None else 0

    def coordinate(self, value, *, vertical=False):
        if self.bounds is None:
            return 0
        left, top, right, bottom, xmin, xmax, ymin, ymax = self.bounds
        if vertical:
            return bottom - round((value - ymin) * (bottom - top) / (ymax - ymin or 1))
        value = self._chart_x(value)
        return left + round((value - xmin) * (right - left) / (xmax - xmin or 1))

    def draw(self, axis=0):
        if axis not in (0, 1, 2):
            raise ValueError("PLOT requires axis mode 0, 1 or 2")
        series = [(column, self.type(column)) for column in range(1, self.columns) if self.type(column)]
        if any(graph_type not in (1, 5) for _, graph_type in series):
            raise ValueError("PLOT supports line and point series in this profile")
        flipper = self.flipper
        flipper.fullscreen()
        rows = self._active_rows()
        if not rows:
            return
        use_previous = axis == 1 and self.bounds is not None
        if not use_previous:
            self.auto_scale()
            left, right = flipper.view.width // 10, flipper.view.width * 9 // 10
            top, bottom = flipper.view.height // 10, flipper.view.height * 9 // 10
            self.bounds = left, top, right, bottom, *self.scale
            flipper.line(left, top, left, bottom, flipper.colors[15])
            flipper.line(left, bottom, right, bottom, flipper.colors[15])
        if axis == 2:
            return
        _, _, _, _, xmin, xmax, ymin, ymax = self.bounds
        for column, graph_type in series:
            color = flipper.colors[self.color(column)]
            previous = None
            for row in rows:
                x, y = self._chart_x(row[0]), row[column]
                if not xmin <= x <= xmax or not ymin <= y <= ymax:
                    previous = None
                    continue
                point = self.coordinate(x), self.coordinate(y, vertical=True)
                if previous is not None and graph_type == 1:
                    flipper.line(*previous, *point, color)
                else:
                    flipper.pixel(*point, color)
                previous = point
