"""Regression tests for the Flipper chart buffer and host raster."""

from decimal import Decimal
import unittest

from plypper.flipper import FLIPPER_FUNCTIONS, Flipper
from plypper.terminal import Terminal


class ChartSurface(Terminal):
    def set_graphics(self, screen):
        self.graphics = screen


class ChartTest(unittest.TestCase):
    def setUp(self):
        self.flipper = Flipper(ChartSurface())
        self.flipper.initialize(6000)
        self.flipper.graph_mode(1)
        self.plot = self.flipper.plot
        self.plot.initialize(2)
        self.plot.type(1, 1)
        self.plot.color(1, 3)

    def call(self, name, *args):
        return FLIPPER_FUNCTIONS[name](self.flipper, *args)

    def manual_axes(self, high=10):
        for axis in self.plot.axes[:2]:
            axis.manual, axis.minimum, axis.maximum, axis.increment = 1, 0, high, 1
        self.plot.axes[0].gone = self.plot.axes[1].gone = 1

    def test_curves_and_supplied_polynomial_use_last_graph(self):
        self.manual_axes()
        for x, y in ((1, 2), (3, 5), (5, 2), (7, 7)):
            self.plot.append(x, y)
        self.call("PLOT", 2)
        self.call("POLY_SEG", 1)
        self.call("POLY_PLOT", 4, -10, 20, 2, 0, 0, Decimal("0.1"))
        x, y = self.plot.coordinate(5), self.plot.coordinate(Decimal("2.5"), vertical=True)
        self.assertEqual(self.flipper.point(x, y), 4)
        self.call("SPLINE_SEG", 2)
        self.call("SPLINE", 1)
        for x, y in self.plot.rows:
            self.assertEqual(self.flipper.point(self.plot.coordinate(x), self.plot.coordinate(y, vertical=True)), 3)

    def test_curve_fit_high_degree_large_offset_and_singular_data(self):
        for x in range(20):
            self.plot.append(1000+x, x**8 + x**3 - 10)
        self.call("POLY_FIT", 1, 8, 0)
        self.assertAlmostEqual(self.call("RET_BCOEF", 8), 1)
        self.assertAlmostEqual(self.call("RET_R2"), 1)
        self.plot.initialize(2)
        for y in range(7):
            self.plot.append(3, y)
        self.call("POLY_FIT", 1, 2, 0)
        self.assertEqual(self.call("RET_R2"), 0)
        self.assertEqual(self.call("RET_BCOEF", 8), 0)

    def test_missing_points_leave_gap_or_connect_across_it(self):
        self.manual_axes()
        for x, y in ((1, 5), (3, -100), (5, 5)):
            self.plot.append(x, y)
        self.call("SET_MISS", 1)
        self.call("SET_MVALUE", -100)
        self.call("PLOT")
        point = self.plot.coordinate(3), self.plot.coordinate(5, vertical=True)
        self.assertEqual(self.flipper.point(*point), 3)
        self.call("SET_MSTYLE", 1)
        self.call("PLOT")
        self.assertEqual(self.flipper.point(*point), 0)

    def test_log_overlay_bar_mark_legend_and_replaced_axis(self):
        for x in (3, 10, 90):
            self.plot.append(x, x)
        self.call("SET_XLOG", 1)
        self.call("SET_YLOG", 1)
        self.call("PLOT", 2)
        left, top, right, bottom = self.plot.bounds
        self.assertEqual(self.plot.coordinate(10), (left + right) // 2)
        self.assertEqual(self.plot.coordinate(10, vertical=True), (top + bottom) // 2)
        self.assertAlmostEqual(self.plot.from_pixel((left + right) // 2), 10)
        self.call("SAY_MARK", 60, 60, 9, 8)
        self.assertEqual(self.flipper.point(60, 60), 8)
        for name, pos in (("HORZ_BAR", (100, 110, 75)), ("VERT_BAR", (50, 60, 80))):
            self.call(name, *pos, 1, 2, Decimal("0.25"))
        self.assertEqual(self.flipper.point(105, 75), 2)
        self.assertEqual(self.flipper.point(80, 55), 2)
        self.call("LEGEND_SET", 1, "series")
        self.call("LEGEND_SAY", 40, 100, 1, 0, 0, 2, 0)
        self.assertEqual(self.flipper.point(38, 98), 15)
        self.call("SET_YLOG", 0)
        self.call("ADD_YSCALE", right, 2, 100, 200, 20, 6)
        self.assertEqual(self.plot.coordinate(150, vertical=True, side=2), (top + bottom) // 2)
        self.assertEqual(self.flipper.point(right, bottom), 6)
