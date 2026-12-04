import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from plypper.terminal import Terminal
from plypper.tool_video import video_mode
from plypper.tpc import color_def, menu_mask, set_tpc_font


class TpcScreenTests(unittest.TestCase):
    def test_ctgr_clear_filler(self):
        screen = Terminal()
        menu_mask(SimpleNamespace(terminal=screen), "TPC", ".")
        rows, attributes = screen.readable_screen()
        self.assertEqual(rows[0][37:42], " TPC ")
        self.assertEqual(rows[1], "▄" * 80)
        self.assertEqual(rows[3], "." * 80)
        self.assertEqual(rows[-2], "▀" * 80)
        self.assertEqual(attributes[0][38], 0x4F)
        self.assertEqual(attributes[3][0], 0x1F)
        self.assertEqual(screen.clear_character, 255)

    def test_monochrome_palette(self):
        screen = Terminal()
        video_mode(screen, 7)
        vm = SimpleNamespace(terminal=screen)
        self.assertEqual(color_def(vm), "W+/N    ,I       ,        ,        ,W/N     ")
        screen.set_color(color_def(vm))
        menu_mask(vm, "TPC", ".")
        _, attributes = screen.readable_screen()
        self.assertEqual(attributes[0][39], 0x70)
        self.assertEqual(attributes[3][1], 0x0F)

    def test_font_bank_depends_on_program_basename(self):
        screen = Terminal()
        with TemporaryDirectory() as directory:
            vm = SimpleNamespace(terminal=screen, program_path=Path(directory) / "App.Debug.ply")
            previous = Path.cwd()
            try:
                os.chdir(directory)
                set_tpc_font(vm)
                self.assertEqual(screen.video.selected, (1, 1))
                (Path(directory) / "App.FNT").write_bytes(b"A" * 4096)
                set_tpc_font(vm)
                self.assertEqual(screen.video.selected, (2, 2))
                self.assertEqual(bytes(screen.video.font(2)), b"A" * 4096)
            finally:
                os.chdir(previous)


if __name__ == "__main__":
    unittest.main()
