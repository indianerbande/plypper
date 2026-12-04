import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from plypper.printer import Printer
from plypper.terminal import Terminal
from plypper.tool_printer import print_screen, print_send, set_print_screen, set_printer_table
from plypper.tool_settings import ToolsSettings
from plypper.tool_sound import sound


class ToolsSettingsTest(unittest.TestCase):
    def test_clipper_options_are_read_at_startup(self):
        with patch.dict(os.environ, {"CLIPPER": "F90;SWAPK:127"}):
            settings = ToolsSettings()
        self.assertEqual(settings.clipper_option("f"), 90)
        self.assertEqual(settings.clipper_option("SWAPK"), 127)
        self.assertEqual(settings.clipper_option("X"), -1)

    def test_packed_frequency_duration_pairs_and_timer_units(self):
        with patch("plypper.tool_sound.play_tone") as play:
            data = b"\xb8\x01\x02\x00\x94\x02\x03\x00".decode("cp437")
            self.assertEqual(sound(False, data, True), "")
            self.assertEqual(play.call_args_list[0].args, (440, 2 / 18.2, False))
            self.assertEqual(play.call_args_list[1].args, (660, 3 / 18.2, False))
            sound(True, 440, 2)
            self.assertEqual(play.call_args.args, (440, 0.02, True))

    def test_direct_output_uses_lpt_capture_and_screen_substitution(self):
        with tempfile.TemporaryDirectory() as temporary:
            port = Path(temporary) / "LPT.PRN"
            target = Path(temporary) / "JOB.PRN"
            printer = Printer(Path("demo.prg"))
            printer.default = port
            printer.target(str(target))
            vm = SimpleNamespace(printer=printer, terminal=Terminal())
            set_printer_table(vm, "A", "B")
            printer.write(b"A")
            self.assertEqual(print_send(vm, "A"), 0)
            self.assertEqual(print_send(vm, "abc", 2), 3)
            vm.terminal.write(0, 0, "A\x01X")
            set_print_screen(vm, 1, "?")
            self.assertEqual(print_screen(vm), "")
            printer.close()
            self.assertEqual(target.read_bytes(), b"B")
            capture = port.read_bytes()
            self.assertTrue(capture.startswith(b"AA?X"))
            self.assertEqual(capture.count(b"\r\n"), vm.terminal.row_count)
