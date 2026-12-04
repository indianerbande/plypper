"""Exercise TPC's file pickers through a compiled PRG against a host directory."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class TpcFilesTest(unittest.TestCase):
    def test_select_directory_then_long_filename_with_both_pickers(self):
        with TemporaryDirectory() as work:
            folder = Path(work) / "MiXeD"
            folder.mkdir()
            selected = folder / "An actual long filename.dat"
            selected.touch()
            (folder / "Skip.bin").touch()
            program = Path(work) / "PICK.PRG"
            program.write_text(r"""PROCEDURE Main
LOCAL h:=FCreate("OUT.TXT"), before, selected
@ 4,12 SAY "Saved screen"
before := SaveScreen(0,0,MaxRow(),MaxCol())
Keyboard Chr(4)+Chr(24)+Chr(13)+Chr(19)+Chr(13)
selected := FileSelect("*.DAT")
FWrite(h,selected+Chr(10))
FWrite(h,IIf(SaveScreen(0,0,MaxRow(),MaxCol())==before,"restored","changed")+Chr(10))
Keyboard "M"+Chr(13)+"A"+Chr(13)
FWrite(h,GetFile()+Chr(10))
FWrite(h,IIf(SaveScreen(0,0,MaxRow(),MaxCol())==before,"restored","changed")+Chr(10))
FClose(h)
RETURN
""", encoding="ascii")
            env = {**os.environ, "PYTHONPATH": str(ROOT), "PLYPPER_LIBRARY_PROFILE": "tpc"}
            for args in (("compile", "PICK.PRG", "-o", "pick.ply"), ("run", "pick.ply")):
                process = subprocess.run([sys.executable, "-m", "plypper", *args], env=env, cwd=work,
                                         capture_output=True, timeout=15)
                self.assertEqual(process.returncode, 0, process.stderr)
            expected = str(selected.resolve())
            self.assertEqual((Path(work) / "OUT.TXT").read_text().splitlines(),
                             [expected, "restored", expected, "restored"])
