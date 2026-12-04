"""OOP desktop painting, button alignment, and modal input on a pipe."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plypper.compiler import FORMAT
from plypper.runtime import Runtime


ROOT = Path(__file__).resolve().parents[1]


class OopMenuScreenTest(unittest.TestCase):
    def setUp(self):
        env = {"PLYPPER_LIBRARY_PROFILE": "oop", "PLYPPER_OOP_DESKTOP": ""}
        with patch.dict(os.environ, env):
            self.vm = Runtime({"format": FORMAT, "version": 1, "entry": "", "routines": {}})
        self.screen = self.vm.terminal

    def test_desktop_show_refresh_and_hide_from_nonzero_cursor(self):
        desk = self.vm.invoke("DESKTOP", [])
        self.vm.get_member(desk, "NEWDESKTOP", ["Top", "Bottom", "."])
        self.screen.write(0, 0, "Previous", 0x4F)
        self.screen.write(24, 76, "End", 0x71)
        original = self.screen.save(0, 0, 24, 79)
        for method, title, offset in (("SHOW", "Top", 38), ("REFRESH", "changed", 36)):
            with self.subTest(method=method):
                desk.values["HEADLINE"] = title
                self.screen.cursor(11, 17)
                self.vm.get_member(desk, method, [])
                self.assertEqual(self.screen.save(0, 0, 0, 79)[::2], (" " * offset + title).ljust(80))
                self.assertEqual(self.screen.save(24, 0, 24, 79)[::2], "Bottom".center(80))
                self.assertEqual(self.screen.save(2, 1, 2, 78)[::2], "." * 78)
                self.assertEqual((self.screen.row, self.screen.col), (2, 1))
        self.screen.cursor(14, 25)
        self.vm.get_member(desk, "HIDE", [])
        self.assertEqual((self.screen.row, self.screen.col), (11, 17))
        self.assertEqual(self.screen.save(0, 0, 24, 79), original)

    def test_button_menu_centers_labels_with_leading_spaces(self):
        self.vm.invoke("MAKESYSTEM", [])
        menu = self.vm.invoke("BUTTONMENU", [])
        self.vm.get_member(menu, "NEWMENU", [8, 10])
        for caption in (" Ja ", " Aender ", " Abbrechen "):
            self.vm.get_member(menu, "ADDBUTTON", [caption])
        with patch.object(self.vm, "inkey", return_value=13):
            self.vm.get_member(menu, "MENUEVENT", [])
        self.assertEqual(self.screen.save(8, 10, 8, 20)[::2], "     Ja    ")
        self.assertEqual(self.screen.save(8, 24, 8, 34)[::2], "   Aender  ")


class OopMenuInputTest(unittest.TestCase):
    def test_modal_input_consumes_queued_keys_and_reports_end_of_input(self):
        source = """PROCEDURE Main()
LOCAL scenario := MemoRead("CASE.TXT"), menu
MakeSystem()
DO CASE
CASE scenario == "message"
   WaitForKey("Waiting", "Message")
CASE scenario == "button"
   menu := ButtonMenu():NewMenu(8,10):AddButton("Button")
   Keyboard "?"
   menu:MenuEvent()
OTHERWISE
   menu := PromptMenu():NewMenu(8,10):AddPrompt("Open"):AddPrompt("Save")
   Keyboard "s"
   menu:MenuEvent()
   ErrorLevel(menu:Active)
ENDCASE
RETURN
"""
        env = {**os.environ, "PYTHONPATH": str(ROOT), "PLYPPER_LIBRARY_PROFILE": "oop"}
        command = [sys.executable, "-m", "plypper"]
        with TemporaryDirectory() as work:
            Path(work, "CHECK.PRG").write_text(source, encoding="ascii")
            build = subprocess.run([*command, "compile", "-o", "check.ply", "CHECK.PRG"],
                                   cwd=work, env=env, capture_output=True)
            self.assertEqual(build.returncode, 0, build.stderr)
            for scenario, keys, status in (("message", b"", 1), ("button", b"", 1),
                                            ("prompt", b"", 1), ("prompt", b"\r", 2)):
                with self.subTest(scenario=scenario, keys=keys):
                    Path(work, "CASE.TXT").write_text(scenario, encoding="ascii")
                    run = subprocess.run([*command, "run", "check.ply"], cwd=work, env=env,
                                         input=keys, capture_output=True, timeout=5)
                    self.assertEqual(run.returncode, status, run.stderr)
                    if status == 1:
                        self.assertIn(b"end of the keyboard input", run.stderr)
                    else:
                        self.assertEqual(run.stderr, b"")
