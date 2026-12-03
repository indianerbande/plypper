"""CAD exchange, editable geometry and input through the Flipper interface."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from plypper.flipper import Flipper
from plypper.terminal import GraphicsPointer


CASE = Path(__file__).resolve().parents[1] / "referenz/dos/fall131"


class Panel:
    def __init__(self):
        self.graphics = None
        self.input = iter(())

    def set_graphics(self, screen):
        self.graphics = screen

    def render_graphics(self):
        pass

    def events(self):
        return self.input


class CadTest(unittest.TestCase):
    def setUp(self):
        self.panel = Panel()
        self.flipper = Flipper(self.panel)
        self.flipper.initialize()
        self.flipper.fullscreen()
        self.flipper.mouse_reset()
        self.cad = self.flipper.cad
        self.cad.setup(17, 0)
        self.cad.layer_open(13)

    def test_native_group_exchange(self):
        c = self.cad
        self.flipper.set_world(200, 150, 10, 20, 1, -1)
        c.add(10, 4, 0, 1, [10, 9, 3, 2, 100, 800], "ring")
        c.add(20, 5, 0, 0, [3, 8, 1, 2, 2, 3, 300, 1, "Hello!"], "text")
        c.add(2, 7, 0, 1, [10, 20, 3, 30, 40, 1, 50, 60, 2], "poly")
        c.edit(0, mark=1)
        c.combine()
        with TemporaryDirectory() as directory:
            output = Path(directory) / "drawing"
            self.assertEqual(c.save(str(output)), 1)
            self.assertEqual(output.read_bytes(), (CASE / "FROMHOST.CAD").read_bytes())
            self.assertEqual(c.read(str(CASE / "FROMDOS.CAD")), 1)
            self.assertEqual(c.layer_count(), 2)
            self.assertFalse(c.layers[1].groups[1].marked)
            self.assertEqual(c.layers[1].groups[0].shapes, c.layers[1].groups[1].shapes)
            for data in (b"", output.read_bytes()[:-3], b"not a drawing"):
                output.write_bytes(data)
                self.assertEqual(c.read(str(output)), 0)
                self.assertEqual(c.layer_count(), 2)

    def test_pointer_draw_edit_snap_and_cancel(self):
        c = self.cad
        self.flipper.set_world(639, 479, 0, 0, 1, 1)
        c.set_hot_view(0)
        c.move_pointer(10, 20)
        self.panel.input = iter([(GraphicsPointer(40, 80, 1), 0)])
        self.assertEqual(c.mouse_object(3, 5, 0, 0, "line"), 1)
        self.assertEqual((c.start, c.end), ((10, 20), (40, 80)))
        self.assertEqual(self.flipper.point(25, 50), 5)
        self.assertEqual(c.find_near(True), 1)
        self.assertEqual(c.hot_seq, 3)
        self.panel.input = iter([(GraphicsPointer(40, 80, 0), 0), (GraphicsPointer(70, 30, 1), 0)])
        c.move(True)
        self.assertEqual(c.obj_array()[8:10], [70, 30])
        self.assertEqual(self.cad.snap(40, 25), (40, 25))
        self.flipper.position.snap_setting(2)
        self.assertEqual(self.cad.snap(40, 25), (70, 30))
        c.set_grid(1, 7, 10, 10)
        self.assertEqual(c.grid_snap(19, 34), (20, 30))
        self.panel.input = iter([("esc", 27)])
        self.assertEqual(c.mouse_object(3, 5, 0, 0), 0)
        self.assertEqual(c.layer_count(), 1)

    def test_interactive_text_and_world_radius(self):
        c = self.cad
        self.flipper.set_world(639, 479, 0, 0, 1, 1)
        c.move_pointer(10, 20)
        self.panel.input = iter([("a", 97), ("b", 98), ("enter", 13)])
        self.assertEqual(c.mouse_object(20, 5, 0, 0, "drag"), 1)
        c.find(1)
        self.assertEqual(c.obj_array(), [20, 5, 0, 0, "drag", 10, 20, 0, 2, 1, 1, 0, 1, "ab"])
        self.panel.input = iter([("esc", 27)])
        self.assertEqual(c.mouse_object(20, 5, 0, 0), 0)
        self.assertEqual(c.layer_count(), 1)
        self.flipper.enter_point = lambda: c.move_pointer(40, 80)
        self.panel.input = iter([("enter", 13), ("esc", 27)])
        self.assertEqual(c.mouse_object(10, 5, 0, 0, "circle"), 0)
        self.assertEqual(c.radius, 60)
        self.assertEqual(c.start, (10, 20))
        self.assertEqual(c.layer_count(), 1)

    def test_clipboard_marks_and_ortho(self):
        c = self.cad
        self.flipper.set_world(639, 479, 0, 0, 1, 1)
        c.add(3, 5, 0, 0, [10, 10, 2, 60, 50, 1], "first")
        c.add(1, 3, 0, 0, [80, 80, 2, 90, 90, 1], "second")
        c.mark_window(2, 2, 2, 70, 70)
        c.mark_snap(0, 0, 5, 2)
        c.find(1)
        self.assertTrue(c.hot.marked)
        self.assertEqual(c.obj_array()[5:7], [15, 12])
        c.to_buffer(1)
        self.assertEqual((c.layer_count(), c.layer_count(0)), (1, 1))
        c.from_buffer(1)
        self.assertEqual((c.layer_count(), c.layer_count(0)), (2, 0))
        c.setup(18, 1)
        c.move_pointer(0, 0)
        self.flipper.enter_point = lambda: c.move_pointer(40, 12)
        self.panel.input = iter([("enter", 13)])
        self.assertEqual(c.mouse_object(3, 9, 0, 0), 1)
        self.assertEqual(c.end, (40, 0))
