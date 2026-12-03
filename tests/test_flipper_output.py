"""Exercise the Flipper drawing surface and its file-based print devices."""

from decimal import Decimal
from pathlib import Path
from shutil import which
import subprocess
from tempfile import TemporaryDirectory
import unittest

from plypper.flipper import FLIPPER_FUNCTIONS, Flipper
from plypper.flipper_image import Raster
from plypper.terminal import Terminal


class VisibleScreen(Terminal):
    def set_graphics(self, screen):
        self.graphics = screen


class PrintDeviceTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name)
        self.terminal = VisibleScreen()
        self.f = Flipper(self.terminal)
        self.f.initialize()

    def call(self, name, *args):
        return FLIPPER_FUNCTIONS[name](self.f, *args)

    def test_vector_pages_preserve_screen_and_emit_paths(self):
        self.f.fullscreen()
        original_screen = self.f.screen
        self.f.pixel(3, 5, 6)
        target = self.work / "chart.ps"
        self.call("PS_OPEN", str(target))
        self.f.fullscreen()
        self.assertIs(self.terminal.graphics, original_screen)
        self.assertEqual(self.f.point(3, 5), 0)
        self.call("PS_LNWIDTH", 7, 25)
        self.f.line(0, 0, 10, 5, 7)
        self.f.select_pattern(1)
        self.f.box(20, 20, 25, 30, 7)
        self.call("PS_EJECT")
        self.assertEqual(self.f.point(1, 0), 0)
        self.f.pixel(2, 5, 6)
        self.call("PS_CLOSE")
        self.assertIs(self.f.screen, original_screen)
        self.assertEqual(self.f.point(3, 5), 6)
        ps = target.read_bytes()
        self.assertIn(b"%%Pages: 2", ps)
        self.assertEqual(ps.count(b"showpage"), 2)
        self.assertIn(b"2.5 setlinewidth", ps)
        self.assertIn(b"46 745 lineto", ps)
        self.assertIn(b"closepath\ngsave fill grestore", ps)
        self.assertIn(b"38 745 moveto", ps)

    def test_hpgl_units_pen_pattern_and_laserjet_wrapper(self):
        target = self.work / "page.hpgl"
        self.f.printer.target(str(target))
        self.call("HP_OPEN", "LJIII_FILE")
        self.call("HP_LNWIDTH", 4, 25)
        self.call("HP_LTPAT", 1, 3, 2)
        units = [20, 20, 0, 0, 100, 100, 10, 20]
        self.call("HP_UNITS", units)
        self.f.fullscreen()
        self.f.select_line_pattern(1)
        self.f.line(0, 0, 19, 19, 4)
        self.call("HPGL_SEND", "CS0;")
        self.call("LJ3_EJECT")
        self.call("HP_CLOSE")
        stream = target.read_bytes()
        self.assertTrue(stream.startswith(b"\x1b%0BIN;"))
        self.assertIn(b"SP4;", stream)
        self.assertIn(b"PW0.25;", stream)
        self.assertIn(b"LT3,2;", stream)
        self.assertIn(b"PA10,120;", stream)
        self.assertIn(b"PA110,20;", stream)
        self.assertIn(b"CS0;\r\n\x1b%1A\x0c\r\x1b%0B", stream)
        self.assertTrue(stream.endswith(b"SP0;\x1b%1A"))

    def test_multiband_assembly_is_a_single_page(self):
        target = self.work / "memory.ps"
        self.f.printer.target(str(target))
        bands = self.call("MPRT_OPEN", 1024, 300, 24)
        self.assertEqual(bands, 2)
        for swath, y in ((2, 241), (1, 15)):
            self.call("MPRT_SWATH", swath)
            self.f.pixel(1, y, 4)
            self.call("MPRT_SCRN", 100, 100, 0, 0)
            if swath == 2:
                self.assertFalse(target.exists())
        self.call("MPRT_CLOSE")
        self.assertIsNone(self.terminal.graphics)
        page = target.read_bytes()
        self.assertEqual(page.count(b"showpage"), 1)
        pixels = bytes.fromhex(page.split(b"false 3 colorimage\n")[1].split(b"grestore")[0].decode("ascii"))
        for y in (15, 241):
            start = (1024*y + 1) * 3
            self.assertEqual(pixels[start:start + 3], b"\xaa\x00\x00")

    def test_monochrome_color_tables_rotation_and_shading(self):
        output = self.f.output
        self.call("PRT_OPTS", 0, 0, 0, 1, 0)
        self.call("PRT_COLORS", [0, 1] + [0] * 14)
        pixels, palette = output.prepare_raster(Raster(2, 1, bytes([0, 1])))
        self.assertEqual((pixels.width, pixels.height), (1, 2))
        self.assertEqual([palette[p] for p in pixels.pixels], ["#ffffff", "#000000"])
        self.call("PRT_OPTS", 1, 1, 0, 0, 0)
        self.call("SHAD_TABLE", 1, [128] * 8)
        pattern, palette = output.prepare_raster(Raster(2, 1, bytes([1, 1])))
        self.assertEqual([palette[p] for p in pattern.pixels], ["#ffffff", "#000000"])
        self.call("COLR_TABLE", list(range(16)))
        self.call("SHAD_TABLE", 1, [100, 50, 0])
        _, palette = output.prepare_raster(Raster(1, 1, b"\x01"))
        self.assertEqual(palette[1], "#ff8000")

    def test_requested_print_abort_and_decimal_page_size(self):
        target = self.work / "page.ps"
        self.f.printer.target(str(target))
        self.assertEqual(self.call("PRT_CHECK", 0), 1)
        self.assertEqual(self.call("MPRT_OPEN", Decimal("102.5"), Decimal("94.25")), 1)
        self.assertEqual(self.call("PRT_ESCAPE", 1), 1)
        self.call("MPRT_SCRN", 100, 100, 0, 0)
        self.assertFalse(target.exists())
        self.assertEqual(self.call("PRT_ESCAPE"), 0)
        self.call("MPRT_SCRN", 100, 100, 0, 0)
        self.assertIn(b"showpage", target.read_bytes())
        self.call("MPRT_CLOSE")

    def test_eject_and_shared_page_captures(self):
        target = self.work / "captures.ps"
        self.f.printer.target(str(target))
        self.f.fullscreen()
        self.call("PRT_OPTS", 1, 0, 0, 0, 0)
        self.call("PRT_AREA", 0, 0, 1, 1, 100, 100, 0, 0)
        self.call("PRT_OPTS", 1, 0, 0, 1, 0)
        self.call("PRT_AREA", 0, 0, 1, 1, 100, 100, 100, 100)
        self.call("PRT_AREA", 0, 0, 1, 1, 100, 100, 100, 100)
        ps = target.read_bytes()
        self.assertIn(b"%%Pages: 2", ps)
        self.assertEqual(ps.count(b"setpagedevice"), 2)
        self.assertEqual(ps.count(b"colorimage"), 3)
        self.assertEqual(ps.count(b"showpage"), 2)

    @unittest.skipUnless(which("gs"), "Ghostscript is optional")
    def test_ghostscript_accepts_mixed_graphics(self):
        target = self.work / "plot.ps"
        self.call("PS_ROTATE", 90)
        self.call("PS_OPEN", str(target))
        self.f.fullscreen()
        self.f.line(0, 0, 150, 100, 7)
        self.f.oval(60, 75, 12, 35, 3)
        self.f.oval_arc(100, 110, 30, 40, 0, 1800, 5, sector=True)
        self.call("PS_CLOSE")
        check = subprocess.run([which("gs"), "-q", "-dBATCH", "-dNOPAUSE", "-sDEVICE=nullpage", str(target)],
                               capture_output=True, timeout=10)
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
