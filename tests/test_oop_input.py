"""Exercise the OOP input profile through a compiled application."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class OopInputTest(unittest.TestCase):
    def test_profile_selects_original_constructor_and_preserves_playable_input(self):
        source_text = """PROCEDURE Main()
LOCAL h, result
MakeSystem()
IF File("RECOVER")
   ErrorBlock({|err| "resume"})
ENDIF
Keyboard "xy"+Chr(13)
result := Eingabe(Space(4), "!!!!", 4, "Message", "Title")
h := FCreate("RESULT.TXT")
FWrite(h, result)
FClose(h)
RETURN
"""
        with TemporaryDirectory() as work:
            source = Path(work) / "INPUT.PRG"
            source.write_text(source_text, encoding="ascii")
            output = source.with_suffix(".ply")
            command = [sys.executable, "-m", "plypper"]
            env = {**os.environ, "PYTHONPATH": str(ROOT)}
            build = subprocess.run([*command, "compile", "-o", output, source], cwd=work, env=env, capture_output=True)
            self.assertEqual(build.returncode, 0, build.stderr)
            for profile, recover, status in (("", False, 0), ("oop", False, 1), ("oop", True, 0)):
                with self.subTest(profile=profile, recover=recover):
                    path = Path(work) / "RESULT.TXT"
                    path.unlink(missing_ok=True)
                    marker = Path(work) / "RECOVER"
                    if recover:
                        marker.touch()
                    else:
                        marker.unlink(missing_ok=True)
                    run = subprocess.run([*command, "run", output], cwd=work,
                                         env={**env, "PLYPPER_LIBRARY_PROFILE": profile},
                                         input=b"", capture_output=True, timeout=10)
                    self.assertEqual(run.returncode, status, run.stderr)
                    if status:
                        self.assertIn(b"BASE/2022  Argument error: ALLTRIM", run.stderr)
                        self.assertFalse(path.exists())
                    else:
                        self.assertEqual(path.read_bytes(), b"XY")
