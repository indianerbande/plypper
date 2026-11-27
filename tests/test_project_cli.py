"""Exercise project paths and JSON diagnostics through the command-line entry point."""

from base64 import b64decode
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


PROJECT = Path(__file__).resolve().parents[1]


class ProjectCliTest(unittest.TestCase):
    def test_build_and_run_use_manifest_paths_outside_the_invocation_directory(self):
        with TemporaryDirectory() as directory:
            caller = Path(directory)
            root = caller / "Clipper Projekt"
            for relative in ("sources", "headers", "compiler", "data"):
                (root / relative).mkdir(parents=True)
            (root / "headers/text.ch").write_bytes('#define GREETING "Grüße"\n'.encode("cp437"))
            (root / "sources/main.prg").write_text(
                '#include "text.ch"\n'
                'PROCEDURE Main\n'
                'LOCAL h := FCreate("RESULT.TXT")\n'
                'SET DECIMALS TO 3\n'
                'FWrite(h, GREETING + LTrim(Str(MaxCol())))\n'
                'FClose(h)\n'
                'RETURN\n', encoding="ascii",
            )
            manifest = root / "plypper.project.json"
            manifest.write_text(json.dumps({
                "version": 1,
                "sourceEncoding": "cp437",
                "build": {"workingDirectory": "compiler", "sources": ["sources/main.prg"],
                          "includeDirectories": ["headers"], "output": "build/main.ply"},
                "run": {"workingDirectory": "data", "textMode": "132x25"},
            }), encoding="utf-8")

            build = self.plypper(caller, "compile", "--project", manifest, "--diagnostics-format", "json")
            self.assertEqual(build.returncode, 0, build.stderr)
            self.assertEqual(json.loads(build.stderr), [])
            program = json.loads((root / "build/main.ply").read_bytes())
            self.assertEqual(program["format"], "plypper-bytecode")
            self.assertIn(["CALL", "_PLYPPER_SET_DECIMALS", 1], program["routines"]["MAIN"]["code"])

            run = self.plypper(root, "run", "--project")
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual((root / "data/RESULT.TXT").read_bytes(), "Grüße131".encode("cp437"))

    def test_invalid_project_has_a_json_diagnostic_without_source_coordinates(self):
        with TemporaryDirectory() as directory:
            caller = Path(directory)
            (caller / "plypper.project.json").write_text('{"version": 2}', encoding="utf-8")
            build = self.plypper(caller, "compile", "--project", "--diagnostics-format=json")

        self.assertEqual(build.returncode, 1)
        self.assertEqual(build.stdout, b"")
        diagnostic, = json.loads(build.stderr)
        self.assertEqual(diagnostic["severity"], "error")
        self.assertIsNone(diagnostic["file"])
        self.assertIsNone(diagnostic["line"])
        self.assertIn("version must be 1", diagnostic["message"])

    def test_text_panel_streams_vga_cells_and_accepts_keyboard_input(self):
        with TemporaryDirectory() as directory:
            work = Path(directory)
            (work / "main.prg").write_bytes(
                ('PROCEDURE Main\n'
                 'SETMODE(50,132)\n'
                 '@ 0,0 SAY "Grüße" COLOR "GR+/B"\n'
                 'IF INKEY(0) == 24\n'
                 '   @ 49,131 SAY "D"\n'
                 'ENDIF\n'
                 'RETURN\n').encode("cp437"),
            )
            build = self.plypper(work, "compile", "-o", "main.ply", "main.prg")
            self.assertEqual(build.returncode, 0, build.stderr)
            result = self.plypper(work, "run", "main.ply", "--text-panel", stdin=b'"down"\n')

        self.assertEqual(result.returncode, 0, result.stderr)
        frames = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertTrue(any(frame["cursor"] and frame["lines"][0].startswith("Grüße") for frame in frames[:-1]))
        screen = frames[-1]
        self.assertEqual((screen["columns"], len(screen["lines"])), (132, 50))
        self.assertTrue(screen["lines"][0].startswith("Grüße"))
        self.assertEqual(screen["lines"][49][131], "D")
        attributes = b64decode(screen["attributes"])
        self.assertEqual(len(attributes), 132 * 50)
        self.assertEqual(attributes[0], 0x1e)
        self.assertIsNone(screen["cursor"])

    def test_text_panel_changes_resolution_without_consuming_a_key(self):
        with TemporaryDirectory() as directory:
            work = Path(directory)
            (work / "main.prg").write_text(
                'PROCEDURE Main\n'
                '@ 0,0 SAY "Clipper" COLOR "GR+/B"\n'
                'IF INKEY(0) == 24 .AND. MAXCOL() == 131 .AND. MAXROW() == 49\n'
                '   @ 49,131 SAY "D"\n'
                'ENDIF\n'
                'IF INKEY(0) == 13 .AND. MAXCOL() == 79 .AND. MAXROW() == 24\n'
                '   @ 24,79 SAY "E"\n'
                'ENDIF\n'
                'RETURN\n', encoding="ascii",
            )
            build = self.plypper(work, "compile", "-o", "main.ply", "main.prg")
            self.assertEqual(build.returncode, 0, build.stderr)
            result = self.plypper(work, "run", "main.ply", "--text-panel", stdin=(
                b'{"textMode":"132x50"}\n"down"\n{"textMode":"80x25"}\n"enter"\n'
            ))

        self.assertEqual(result.returncode, 0, result.stderr)
        frames = [json.loads(line) for line in result.stdout.splitlines()]
        expanded = [frame for frame in frames if frame["columns"] == 132]
        self.assertTrue(any(frame["lines"][49][131] == "D" for frame in expanded))
        self.assertTrue(all(frame["lines"][0].startswith("Clipper") for frame in expanded))
        screen = frames[-1]
        self.assertEqual((screen["columns"], len(screen["lines"])), (80, 25))
        self.assertEqual(screen["lines"][24][79], "E")
        self.assertEqual(b64decode(screen["attributes"])[0], 0x1e)

    def plypper(self, work, *args, stdin=None):
        return subprocess.run(
            [sys.executable, "-m", "plypper", *map(str, args)], cwd=work,
            env={**os.environ, "PYTHONPATH": str(PROJECT)}, input=stdin, capture_output=True, timeout=15,
        )
