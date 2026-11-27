"""Checks for mode selection and window resizing that preserve the DOS grid."""

from types import SimpleNamespace
import unittest

from plypper.compiler import FORMAT
from plypper.runtime import Runtime
from plypper.terminal import REVERSE, TEXT_MODES, Terminal


MODES = {"80x25", "80x43", "80x50", "132x25", "132x43", "132x50"}


class TextModeTest(unittest.TestCase):
    def test_default_and_allowed_modes(self):
        self.assertEqual(set(TEXT_MODES), MODES)
        runtime = Runtime({"format": FORMAT, "version": 1, "entry": "", "routines": {}})
        self.assertEqual((runtime.invoke("MAXROW", []), runtime.invoke("MAXCOL", [])), (24, 79))
        for name, (rows, columns) in TEXT_MODES.items():
            with self.subTest(mode=name):
                self.assertTrue(runtime.invoke("SETMODE", [rows, columns]))
                self.assertEqual(runtime.invoke("MAXROW", []), rows - 1)
                self.assertEqual(runtime.invoke("MAXCOL", []), columns - 1)
                runtime.terminal.write(rows - 1, columns - 1, "AB", REVERSE)
                self.assertEqual(runtime.terminal.save(rows - 1, columns - 1, rows - 1, columns - 1), "A\x70")
                self.assertEqual(len(runtime.terminal.rows), rows)
                self.assertTrue(all(len(row) == columns for row in runtime.terminal.rows))

    def test_unsupported_mode_keeps_the_screen(self):
        terminal = Terminal(TEXT_MODES["132x43"])
        terminal.write(42, 131, "X")
        self.assertFalse(terminal.set_mode(40, 100))
        self.assertEqual((terminal.row_count, terminal.column_count), (43, 132))
        self.assertEqual(terminal.save(42, 131, 42, 131), "X\x07")


class WindowResizeTest(unittest.TestCase):
    def setUp(self):
        try:
            from plypper.window import WindowTerminal
        except ImportError as error:
            self.skipTest(f"Tkinter is unavailable: {error}")
        try:
            self.window = WindowTerminal(TEXT_MODES["80x25"])
        except ValueError as error:
            self.skipTest(str(error))
        self.addCleanup(self.window.destroy)

    def test_resize_changes_only_cell_pixels(self):
        window = self.window
        for name, (rows, columns) in TEXT_MODES.items():
            with self.subTest(mode=name):
                window.set_mode(rows, columns)
                window.clear()
                window.write(0, 0, "X")
                window.write(rows - 1, columns - 1, "Y", REVERSE)
                stored = window.save(0, 0, rows - 1, columns - 1)
                sizes = []
                for geometry in ("650x420", "1000x650"):
                    window.root.geometry(geometry)
                    window.root.update()
                    window.root.update_idletasks()
                    self.assertEqual((window.row_count, window.column_count), (rows, columns))
                    self.assertEqual(window.save(0, 0, rows - 1, columns - 1), stored)
                    x0, y0, x1, y1 = window.canvas.coords("screen")
                    self.assertEqual((x1 - x0, y1 - y0), (columns * window.cell_width, rows * window.cell_height))
                    self.assertEqual(window.canvas.coords("cell-0-0"), [x0, y0])
                    last_cell = f"cell-{rows - 1}-{columns - 1}"
                    self.assertEqual(
                        window.canvas.coords(last_cell),
                        [x1 - window.cell_width, y1 - window.cell_height],
                    )
                    self.assertGreaterEqual(x0, 0)
                    self.assertGreaterEqual(y0, 0)
                    self.assertLessEqual(x1, window.canvas.winfo_width())
                    self.assertLessEqual(y1, window.canvas.winfo_height())
                    sizes.append((window.cell_width, window.cell_height))
                self.assertGreater(sizes[1], sizes[0])

    def test_window_keys_use_clipper_codes(self):
        window = self.window
        inputs = [("Down", "", 0), ("a", "a", 0), ("Tab", "\t", 1), ("Insert", "", 0), ("Return", "\r", 0)]
        for name, char, state in inputs:
            window.key_pressed(SimpleNamespace(keysym=name, char=char, state=state))
        self.assertEqual(
            [next(window.events()) for _ in inputs],
            [("down", 24), ("a", 97), ("backtab", 271), ("insert", 22), ("enter", 13)],
        )

    def test_blink_hides_only_the_glyph(self):
        window = self.window
        window.write(1, 2, "E", 0x94)
        window.root.update()
        self.assertEqual(window.canvas.itemcget("cell-1-2", "fill"), "#aa0000")
        self.assertEqual(window.canvas.itemcget("bg-1-2", "fill"), "#0000aa")
        self.assertIsNotNone(window.blink_id)
        window.blink_visible = False
        window.invalidate()
        window.root.update_idletasks()
        self.assertFalse(window.canvas.find_withtag("cell-1-2"))
        self.assertEqual(window.canvas.itemcget("bg-1-2", "fill"), "#0000aa")
        self.assertEqual(window.save(1, 2, 1, 2).encode("cp437"), b"E\x94")
