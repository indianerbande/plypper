"""Polynomial least squares and interpolated curve drawing for Flipper charts."""

from decimal import Decimal, localcontext
from math import comb

from .numeric import FormattedNumber


def polynomial(coefficients, x):
    result = Decimal(0)
    for coefficient in reversed(coefficients):
        result = result * x + coefficient
    return result


def least_squares(samples, degree):
    """Solve in centered coordinates, then convert to coefficients in powers of x."""
    with localcontext() as context:
        context.prec = 64
        center = sum(x for x, _ in samples) / len(samples)
        size = max(abs(x - center) for x, _ in samples)
        if not size:
            return [], 0
        points = [((x - center) / size, y) for x, y in samples]
        powers = [[Decimal(1)] for _ in points]
        for (x, _), row in zip(points, powers):
            for _ in range(2 * degree):
                row.append(row[-1] * x)
        moments = list(map(sum, zip(*powers)))
        matrix = []
        for i in range(degree + 1):
            target = sum(row[i] * y for row, (_, y) in zip(powers, points))
            matrix.append(moments[i:i + degree + 1] + [target])
        for col in range(degree + 1):
            pivot = max(range(col, degree + 1), key=lambda row: abs(matrix[row][col]))
            if abs(matrix[pivot][col]) < Decimal("1e-50"):
                return [], 0
            matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
            divisor = matrix[col][col]
            matrix[col] = [value / divisor for value in matrix[col]]
            for row in range(degree + 1):
                if row != col:
                    factor = matrix[row][col]
                    matrix[row] = [a - factor * b for a, b in zip(matrix[row], matrix[col])]
        relative = [row[-1] for row in matrix]
        mean_y = sum(y for _, y in points) / len(points)
        variance = sum((y - mean_y) ** 2 for _, y in points)
        if not variance or abs(relative[-1]) < max(map(abs, relative)) * Decimal("1e-45"):
            return [], 0
        error = sum((polynomial(relative, x) - y) ** 2 for x, y in points)
        coefficients = [Decimal(0)] * (degree + 1)
        for i, coefficient in enumerate(relative):
            for j in range(i + 1):
                shift = (-center) ** (i - j) if i > j else 1
                coefficients[j] += coefficient * comb(i, j) * shift / size ** i
        return coefficients, 1 - error / variance


def clipped_segment(x0, y0, x1, y1, bounds):
    """Clip a segment before rasterizing it, including crossings of the entire plot."""
    left, top, right, bottom = bounds
    dx, dy = x1 - x0, y1 - y0
    start, stop = 0, 1
    for direction, distance in ((-dx, x0 - left), (dx, right - x0), (-dy, y0 - top), (dy, bottom - y0)):
        if direction == 0:
            if distance < 0:
                return None
        elif direction < 0:
            start = max(start, distance / direction)
        else:
            stop = min(stop, distance / direction)
        if start > stop:
            return None
    return round(x0 + start * dx), round(y0 + start * dy), round(x0 + stop * dx), round(y0 + stop * dy)


class Curves:
    def fit_polynomial(self, column, degree, show=1):
        degree, column = int(degree), int(column)
        self.coefficients, self.r_squared = [], 0
        self.degree = min(8, max(0, degree))
        if degree != self.degree or not degree or not 1 <= column < self.columns:
            return
        rows = [row for row in self._active_rows() if not self.missing(row, column)][:50]
        if len(rows) <= degree:
            return
        samples = [(Decimal(self._chart_x(row[0])), Decimal(row[column])) for row in rows]
        self.coefficients, self.r_squared = least_squares(samples, degree)
        if self.coefficients and show:
            if self.bounds is None:
                self.draw(2)
            xs = [x for x, _ in samples]
            self.draw_polynomial(self.color(column), min(xs), max(xs), degree, *self.coefficients,
                                 side=self.series_side(column))

    def coefficient(self, index):
        index = int(index)
        return FormattedNumber(self.coefficients[index] if 0 <= index < len(self.coefficients) else 0, 2)

    def draw_polynomial(self, color, low, high, degree, *coefficients, side=1):
        if self.bounds is None or not 0 <= degree <= 8 or len(coefficients) != degree + 1:
            return
        low = Decimal(max(low, self.draw_axes[0].low))
        high = Decimal(min(high, self.draw_axes[0].high))
        if low > high:
            return
        coefficients = tuple(map(Decimal, coefficients))
        width = abs(self.coordinate(high) - self.coordinate(low))
        count = max(1, width // self.poly_segment)

        def points():
            for i in range(count + 1):
                x = low + (high - low) * i / count
                yield self.coordinate(x), self.coordinate(polynomial(coefficients, x), vertical=True, side=side)
        with localcontext() as context:
            context.prec = 64
            self._stroke_curve(points(), color)

    def _stroke_curve(self, points, color):
        previous = None
        for point in points:
            if previous is not None:
                segment = clipped_segment(*previous, *point, self.bounds)
                if segment is not None:
                    self.flipper.line(*segment, color)
            previous = point

    def spline(self, column):
        column = int(column)
        if not 1 <= column < self.columns:
            return
        if self.bounds is None:
            self.draw(2)
        if self.bounds is None:
            return
        side = self.series_side(column)
        points = []
        for row in self._active_rows():
            if self.missing(row, column):
                if self.missing_style:
                    self._draw_spline(points, self.color(column))
                    points = []
                continue
            points.append((self.coordinate(row[0]), self.coordinate(row[column], vertical=True, side=side)))
        self._draw_spline(points, self.color(column))

    def _draw_spline(self, points, color):
        if len(points) < 2:
            return
        controls = [points[0], *points, points[-1]]

        def curve():
            yield points[0]
            for i in range(len(points) - 1):
                before, start, end, after = controls[i:i + 4]
                span = max(abs(end[0] - start[0]), abs(end[1] - start[1]))
                count = max(1, min(4096, span // self.spline_segment))
                for step in range(1, count + 1):
                    t = Decimal(step) / count
                    yield tuple(spline_coordinate(*axis, t) for axis in zip(before, start, end, after))

        self._stroke_curve(curve(), color)


def spline_coordinate(before, start, end, after, t):
    """Catmull-Rom interpolation between start and end on one axis."""
    linear = end - before
    quadratic = 2 * before - 5 * start + 4 * end - after
    cubic = after - before + 3 * (start - end)
    return round(start + t * (linear + t * (quadratic + t * cubic)) / 2)
