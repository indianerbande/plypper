"""Presentation of Tools video pages, palettes, virtual screens and glyph banks."""

from base64 import b64decode
import unittest

from plypper.terminal import ansi_color
from plypper.text_panel import TextPanelTerminal
from plypper.tool_video import first, font_select, set_font, set_maximum, set_lines, set_page, set_scrstr, vga_palette


class ToolsVideoTest(unittest.TestCase):
    def setUp(self):
        self.frames = []
        self.panel = TextPanelTerminal((25, 80), lambda: None, self.frames.append)

    def frame(self):
        self.panel.present(immediate=True)
        return self.frames[-1]

    def test_nested_display_updates_present_together(self):
        panel = self.panel
        original = self.frame()
        panel.begin_display()
        panel.write(0, 0, "A")
        panel.begin_display()
        panel.write(0, 1, "B", 0x14)
        panel.end_display()
        self.assertEqual(panel.display_depth, 1)
        self.assertEqual(panel.save(0, 0, 0, 1), "A\x07B\x14")
        self.assertIs(self.frame(), original)
        self.assertEqual(len(self.frames), 1)
        panel.end_display()
        self.assertEqual(self.frames[-1]["lines"][0][:2], "AB")
        self.assertEqual(len(self.frames), 2)
        panel.end_display()
        self.assertEqual(panel.display_depth, 0)
        self.assertEqual(len(self.frames), 2)

    def test_blink_mode_changes_the_display_without_rewriting_cells(self):
        panel = self.panel
        panel.write(0, 0, "X", 0x94)
        self.assertNotIn("blink", self.frame())
        self.assertTrue(panel.set_blink(False))
        frame = self.frames[-1]
        self.assertIs(frame["blink"], False)
        self.assertEqual(b64decode(frame["attributes"])[0], 0x94)
        self.assertEqual(ansi_color(0x94), "\x1b[31;44;5m")
        self.assertEqual(ansi_color(0x94, False), "\x1b[31;104m")
        self.assertFalse(panel.set_blink(True))
        self.assertNotIn("blink", self.frames[-1])

    def test_video_pages_and_scratch_stay_hidden_until_selected(self):
        panel = self.panel
        panel.write(2, 4, "V")
        set_page(panel, 1, True)
        panel.write(2, 4, "H")
        frame = self.frame()
        self.assertEqual(frame["lines"][2][4], "V")
        self.assertEqual(frame["cursor"]["row"], 2)
        set_page(panel, 1)
        self.assertEqual(self.frame()["lines"][2][4], "H")
        set_scrstr(panel, True)
        panel.clear()
        panel.write(2, 4, "S")
        self.assertEqual(self.frame()["lines"][2][4], "H")
        set_scrstr(panel, False)
        self.assertEqual(panel.save(2, 4, 2, 4)[0], "H")

    def test_resizing_preserves_the_visible_and_hidden_pages(self):
        panel = self.panel
        panel.write(0, 2, "B")
        set_page(panel, 1, True)
        panel.write(0, 2, "H")
        panel.resize_panel(43, 132)
        self.assertEqual(self.frame()["lines"][0][2], "B")
        panel.write(42, 131, "X")
        set_page(panel, 1)
        self.assertEqual(self.frame()["lines"][42][131], "X")
        self.assertEqual(self.frame()["lines"][0][2], "H")

    def test_viewport_shows_the_selected_part_of_the_grid(self):
        panel = self.panel
        set_maximum(panel, 0, 39)
        set_maximum(panel, 1, 99)
        panel.write(39, 99, "X")
        first(panel, 0, 15)
        first(panel, 1, 20)
        frame = self.frame()
        self.assertEqual((len(frame["lines"]), frame["columns"]), (25, 80))
        self.assertEqual(frame["lines"][-1][-1], "X")
        self.assertEqual(len(b64decode(frame["attributes"])), 2000)

    def test_line_limit_waits_for_panel_input_on_explicit_line_feeds(self):
        keys = []
        self.panel.read_key = lambda: keys.append("read") or "enter"
        set_lines(self.panel, 2)
        self.panel.output("A" * 80 + "\n")
        self.assertEqual(keys, [])
        self.panel.next_line()
        self.assertEqual(keys, ["read"])
        set_lines(self.panel)
        self.panel.output("\n\n")
        self.assertEqual(keys, ["read"])

    def test_custom_font_and_palette_are_available_to_renderer(self):
        panel = self.panel
        source = bytes(range(16)).decode("cp437")
        set_font(panel, source, 2, 66, 1)
        font_select(panel, 1, 2)
        vga_palette(panel, 3, 63, 0, 63)
        frame = self.frame()
        font = frame["font"]
        glyph = font["characters"].index("B") * font["height"]
        self.assertEqual(b64decode(font["bright"])[glyph:glyph + 16], bytes(range(16)))
        self.assertEqual(frame["palette"][3], "#ff00ff")
