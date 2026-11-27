"""Smoke-test a native package when the optional build dependency is installed."""

from importlib.util import find_spec
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(sys.platform in ("win32", "darwin"), "requires a native Windows or macOS build")
@unittest.skipUnless(find_spec("PyInstaller"), "requires PyInstaller")
class NativeBundleTest(unittest.TestCase):
    def test_bundle_contains_program_and_runtime(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            source = work / "MAIN.PRG"
            source.write_text(
                'PROCEDURE Main\n'
                'LOCAL handle := FCreate("RESULT.TXT")\n'
                'FWrite(handle, "Bundled program")\n'
                'FClose(handle)\n'
                'ErrorLevel(7)\n'
                'RETURN\n',
                encoding="ascii",
            )
            program = work / "main.ply"
            output = work / "output with spaces"
            name = "Bundle Test"
            cli = [sys.executable, "-m", "plypper"]
            subprocess.run([*cli, "compile", "-o", program, source], cwd=ROOT, check=True)
            subprocess.run(
                [*cli, "bundle", program, "--name", name, "--output-dir", output],
                cwd=ROOT, check=True, timeout=180,
            )

            if sys.platform == "win32":
                program.unlink()
                source.unlink()
                environment = {key: value for key, value in os.environ.items() if not key.upper().startswith("PYTHON")}
                environment["PATH"] = str(Path(os.environ["SystemRoot"]) / "System32")
                result = subprocess.run(
                    [output / f"{name}.exe"], cwd=work, env=environment,
                    capture_output=True, timeout=30,
                )
                self.assertEqual(result.returncode, 7, result.stderr)
                self.assertEqual((work / "RESULT.TXT").read_bytes(), b"Bundled program")
            else:
                contents = output / f"{name}.app" / "Contents"
                info = plistlib.loads((contents / "Info.plist").read_bytes())
                self.assertTrue((contents / "MacOS" / info["CFBundleExecutable"]).is_file())
                self.assertEqual((contents / "Resources" / "program.ply").read_bytes(), program.read_bytes())
                subprocess.run(["codesign", "--verify", "--deep", "--strict", contents.parent], check=True)
