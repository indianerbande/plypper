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
    def test_conflicting_class_headers_report_the_second_include(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            source = root / "main.prg"
            wrapper = root / "objects.ch"
            output = root / "main.ply"
            (root / "SUPERCLS.CH").write_text("#define SUPERCLASS_LOADED\n", encoding="ascii")
            wrapper.write_text('#include "sUpErClS.cH"\n', encoding="ascii")
            cases = (
                ('#include "CLASS(Y).CH"\n#include "SUPERCLS.CH"\n', source, 2),
                ('#include "SUPERCLS.CH"\n#include "CLASS(Y).CH"\n', source, 2),
                ('#include "CLASS(Y).CH"\n#include "objects.ch"\n', wrapper, 1),
            )
            for includes, file, line in cases:
                with self.subTest(includes=includes):
                    source.write_text(includes + "PROCEDURE Main\nRETURN\n", encoding="ascii")
                    build = self.plypper(root, "compile", source, "-o", output, "--diagnostics-format=json")
                    self.assertEqual(build.returncode, 2, build.stderr)
                    diagnostic, = json.loads(build.stderr)
                    self.assertEqual((diagnostic["file"], diagnostic["line"]), (str(file), line))
                    self.assertEqual(diagnostic["code"], "R2001")
                    self.assertIn("either SUPERCLS.CH or CLASS(Y).CH", diagnostic["message"])
                    self.assertFalse(output.exists())

            source.write_text(
                '#include "CLASS(Y).CH"\n'
                '#ifdef USE_SUPERCLASS\n#include "objects.ch"\n#endif\n'
                '#include "CLASS(Y).CH"\n'
                'PROCEDURE Main\nRETURN\n',
                encoding="ascii",
            )
            build = self.plypper(root, "compile", source, "-o", output)
            self.assertEqual(build.returncode, 0, build.stderr)

    def test_artifact_uses_matching_run_settings_without_loading_sources(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "data").mkdir()
            manifest = root / "plypper.project.json"
            manifest.write_text(json.dumps({
                "version": 1,
                "build": {"clp": "Program.CLP"},
                "run": {"workingDirectory": "data", "textMode": "132x25", "arguments": ["from-project"]},
            }), encoding="utf-8")
            clp = root / "Program.CLP"
            clp.write_text("MAIN.PRC\n", encoding="ascii")
            source = root / "MAIN.PRC"
            source.write_text(
                'PROCEDURE Main\n'
                'LOCAL h := FCreate("RESULT.TXT")\n'
                'FWrite(h, DOSPARAM() + LTrim(Str(MaxCol())))\n'
                'FClose(h)\n'
                'RETURN\n', encoding="ascii",
            )
            build = self.plypper(root, "compile", "--clp", clp)
            self.assertEqual(build.returncode, 0, build.stderr)
            clp.unlink()
            source.unlink()

            run = self.plypper(root, "run", "--artifact", "build/Program.ply")
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual((root / "data/RESULT.TXT").read_bytes(), b"from-project131")

    def test_artifact_without_a_matching_project_runs_beside_the_bytecode(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "bin").mkdir()
            (root / "plypper.project.json").write_text(json.dumps({
                "version": 1,
                "build": {"sources": ["other.prg"], "output": "bin/other.ply"},
                "run": {"workingDirectory": "missing"},
            }), encoding="utf-8")
            (root / "MAIN.PRC").write_text('FClose(FCreate("RESULT.TXT"))\n', encoding="ascii")
            build = self.plypper(root, "compile", "MAIN.PRC", "-o", "bin/Program.PLY")
            self.assertEqual(build.returncode, 0, build.stderr)
            run = self.plypper(root, "run", "--artifact", "bin/Program.PLY")
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertTrue((root / "bin/RESULT.TXT").is_file())

    def test_tpc_menu_quit_and_printer_output_use_the_project_runtime_settings(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "test.CLP").write_text("MAIN.PRC\n", encoding="ascii")
            (root / "plypper.project.json").write_text(json.dumps({
                "version": 1,
                "build": {"clp": "test.CLP"},
                "run": {"arguments": ["/T:NO"]},
            }), encoding="utf-8")
            (root / "MAIN.PRC").write_text(
                '#translate BLOCKED(<value>) => Eval(<{value}>)\n'
                'PROCEDURE Main\n'
                'IF BLOCKED({|| 2}) != 2\n'
                '   ErrorLevel(98)\n'
                '   QUIT\n'
                'ENDIF\n'
                'SET DATE GERMAN\n'
                'SET CONSOLE OFF\n'
                'SET ALTERNATE TO "PREFS.INI"\n'
                'SET ALTERNATE ON\n'
                '?? "[System]"\n'
                '? "Option=" + DOSPARAM()\n'
                'SET ALTERNATE TO\n'
                'SET CONSOLE ON\n'
                'SET DEVICE TO PRINT\n'
                '@ 0,1 SAY Transform(CToD("03.02.96"), "99,99,99")\n'
                '@ 1,2 SAY ProfileGet("System", "Option", "PREFS.INI") + Chr(12)\n'
                'SET DEVICE TO SCREEN\n'
                'MenuMask("TPC")\n'
                'IF PopUp("First|Exit", 5, 10) == 2\n'
                '   InChild()\n'
                'ENDIF\n'
                'ErrorLevel(99)\n'
                'RETURN\n'
                'PROCEDURE InChild\n'
                'QUIT\n', encoding="ascii",
            )
            build = self.plypper(root, "compile", "--clp", "test.CLP")
            self.assertEqual(build.returncode, 0, build.stderr)
            run = self.plypper(root, "run", "--clp", "test.CLP", "--text-panel", stdin=b'"down"\n"enter"\n')
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual((root / "test.PRN").read_bytes(), b" 03.02.96\r\n  /T:NO\x0c")
            self.assertTrue(any("First" in "".join(frame["lines"]) for frame in
                                map(json.loads, run.stdout.splitlines())))

    def test_clp_links_sources_in_list_order_and_runs_from_its_directory(self):
        with TemporaryDirectory() as directory:
            caller = Path(directory)
            root = caller / "project"
            (root / "Sources").mkdir(parents=True)
            clp = root / "Program.CLP"
            clp.write_bytes('"SOURCES\\Zürich Start.PRC"\r\n\r\nAUX\r\n\x1aignored\r\n'.encode("cp437"))
            (root / "Sources/Zürich Start.prc").write_text(
                'PROCEDURE Start\n'
                'LOCAL h := FCreate("RESULT.TXT")\n'
                'FWrite(h, Aux())\n'
                'FClose(h)\n'
                'RETURN\n', encoding="ascii",
            )
            (root / "aux.PRG").write_text('FUNCTION Aux\nRETURN "linked"\n', encoding="ascii")

            build = self.plypper(caller, "compile", "--clp", clp, "--diagnostics-format=json")
            self.assertEqual(build.returncode, 0, build.stderr)
            self.assertEqual(json.loads(build.stderr), [])
            self.assertEqual(json.loads((root / "build/Program.ply").read_bytes())["entry"], "START")
            self.assertFalse((root / "RESULT.TXT").exists())

            run = self.plypper(caller, "run", "--clp", clp)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual((root / "RESULT.TXT").read_bytes(), b"linked")

    def test_clp_reports_missing_source_at_the_list_line(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            clp = root / "Broken.CLP"
            clp.write_bytes(b"\r\nMISSING.PRC\r\n")
            build = self.plypper(root, "compile", "--clp", clp, "--diagnostics-format=json")

        self.assertEqual(build.returncode, 2)
        diagnostic, = json.loads(build.stderr)
        self.assertEqual((diagnostic["file"], diagnostic["line"]), (str(clp.resolve()), 2))
        self.assertEqual(diagnostic["message"], "Source file not found: MISSING.PRC")

    def test_clp_uses_manifest_settings_and_keeps_distinct_output_targets(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("headers", "data"):
                (root / name).mkdir()
            (root / "headers/text.ch").write_text('#define TEXT "linked"\n', encoding="ascii")
            (root / "code.prc").write_text(
                '#include "text.ch"\n'
                'PROCEDURE Main\n'
                'LOCAL h := FCreate("RESULT.TXT")\n'
                'FWrite(h, TEXT)\n'
                'FClose(h)\n'
                'RETURN\n', encoding="ascii",
            )
            for name in ("Configured.CLP", "Other.CLP"):
                (root / name).write_bytes(b"CODE.PRC\r\n")
            (root / "plypper.project.json").write_text(json.dumps({
                "version": 1,
                "build": {"clp": "Configured.CLP", "includeDirectories": ["headers"], "output": "custom.ply"},
                "run": {"workingDirectory": "data"},
            }), encoding="utf-8")

            build = self.plypper(root, "compile", "--project")
            self.assertEqual(build.returncode, 0, build.stderr)
            self.assertTrue((root / "custom.ply").is_file())
            run = self.plypper(root, "run", "--clp", "Configured.CLP")
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual((root / "data/RESULT.TXT").read_bytes(), b"linked")
            build = self.plypper(root, "compile", "--clp", "Other.CLP")
            self.assertEqual(build.returncode, 0, build.stderr)
            self.assertTrue((root / "build/Other.ply").is_file())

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

    def test_nextkey_peeks_at_text_panel_input_and_handles_end_of_input(self):
        source = PROJECT / "referenz/dos/fall251/CHECK.PRG"
        expected = source.parent / "erwartet/RESULT.TXT"
        with TemporaryDirectory() as directory:
            work = Path(directory)
            build = self.plypper(work, "compile", "-o", "main.ply", source)
            self.assertEqual(build.returncode, 0, build.stderr)
            result = self.plypper(work, "run", "main.ply", "--text-panel", stdin=b'"right"\n"q"\n')
            self.assertEqual(result.returncode, 7, result.stderr)
            self.assertEqual((work / "RESULT.TXT").read_bytes(), expected.read_bytes())

    def test_standard_output_preserves_the_text_panel_protocol(self):
        with TemporaryDirectory() as directory:
            work = Path(directory)
            (work / "main.prg").write_bytes(
                ('PROCEDURE Main\n'
                 'SET CONSOLE OFF\n'
                 'OutStd("Grüße", "vom Panel")\n'
                 'OutErr("Grüße", "von stderr")\n'
                 'RETURN\n').encode("cp437"),
            )
            build = self.plypper(work, "compile", "-o", "main.ply", "main.prg")
            self.assertEqual(build.returncode, 0, build.stderr)
            result = self.plypper(work, "run", "main.ply", "--text-panel")

        self.assertEqual(result.returncode, 0, result.stderr)
        frames = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertTrue(frames[-1]["lines"][0].startswith("Grüße vom Panel"))
        self.assertEqual(result.stderr.decode("utf-8"), "Grüße von stderr")

    def test_screen_pictures_format_say_and_get_values(self):
        with TemporaryDirectory() as directory:
            work = Path(directory)
            (work / "main.prg").write_text(
                'PROCEDURE Main\n'
                'LOCAL n := 7\n'
                '@ 0,0 SAY 123456 PICTURE "99,99,99" COLOR "GR+/B"\n'
                '@ 1,0 GET n VALID n > 0 PICTURE "99"\n'
                'READ\n'
                'RETURN\n', encoding="ascii",
            )
            build = self.plypper(work, "compile", "-o", "main.ply", "main.prg")
            self.assertEqual(build.returncode, 0, build.stderr)
            result = self.plypper(work, "run", "main.ply", "--text-panel", stdin=b'"enter"\n')

        self.assertEqual(result.returncode, 0, result.stderr)
        screen = json.loads(result.stdout.splitlines()[-1])
        self.assertEqual(screen["lines"][0][:8], "12,34,56")
        self.assertEqual(screen["lines"][1][:2], " 7")
        self.assertEqual(b64decode(screen["attributes"])[0], 0x1e)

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
