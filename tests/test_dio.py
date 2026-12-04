"""DIO4CL53 archive coverage, source linking and per-runtime window colors."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from plypper.compiler import FORMAT, compile_module
from plypper.dio import DIO_FUNCTIONS
from plypper.dio_link import MODULES, link_sources
from plypper.runtime import BUILTIN_NAMES, Runtime, RuntimeFault


CASES = Path(__file__).resolve().parents[1] / "referenz/dos"
PUBLICS = [line.split() for line in (CASES / "fall164/erwartet/EXPORTS.TXT").read_text().splitlines()]
CLIPPER = {symbol for _, symbol in PUBLICS if symbol.isupper()}


class DioTests(unittest.TestCase):
    def test_native_link_names_and_c_helpers(self):
        self.assertEqual(len(PUBLICS), 156)
        self.assertEqual(len({module for module, _ in PUBLICS}), 17)
        self.assertEqual({name for _, name in PUBLICS} - CLIPPER,
                         {"_daysinmonth", "_daytable", "_minsuptomonth"})
        names = {name[:10] for name in DIO_FUNCTIONS}
        self.assertEqual(len(names), 53)
        self.assertTrue(names <= CLIPPER)
        for name, function in DIO_FUNCTIONS.items():
            self.assertIs(DIO_FUNCTIONS[name[:10]], function)

    def test_profile_selection_and_color_state(self):
        program = {"format": FORMAT, "version": 1, "entry": "", "routines": {}, "library_profile": "dio4cl53"}
        vm = Runtime(program)
        self.assertIsNone(vm.invoke("WINTEXTCOLOR", ["W/B"]))
        self.assertEqual(vm.invoke("WINTEXTCOL", []), "W/B")
        self.assertIsNone(Runtime(program).invoke("WINTEXTCOL", []))
        vm.library_profile = "reicom"
        with self.assertRaisesRegex(RuntimeFault, "Unresolved symbol"):
            vm.invoke("WINTEXTCOL", [])

    def test_application_override_and_external_pull_only_needed_modules(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for module in MODULES:
                (root / (module + ".PRC")).write_text(f"FUNCTION {module}()\nRETURN NIL\n")
            (root / "DIOMENU.PRC").write_text(
                'FUNCTION MenuEntryLong()\nRETURN ApplicationName()\n'
                'FUNCTION ApplicationName()\nRETURN "library"\n')
            app = root / "MAIN.PRG"
            app.write_text('EXTERNAL MENUENTRYLO\nFUNCTION Main()\nLOCAL fn := "MENUENTRYLONG"\n'
                           'RETURN &fn()\nFUNCTION APPLICATIO()\nRETURN "application"\n')
            program = link_sources(compile_module(app, [], [], False), BUILTIN_NAMES, root, [])
        self.assertIn("MENUENTRYLONG", program["routines"])
        self.assertNotIn("DIOCALC", program["routines"])
        self.assertEqual(Runtime(program).invoke("MAIN", []), "application")

    @unittest.skipUnless(os.getenv("DIO4CL53_SOURCES") and os.getenv("DIO4CL53_ROOT"),
                         "requires the local DIO Clipper sources and headers")
    def test_full_archive_link_including_implicit_get_dependencies(self):
        includes = [Path(os.environ["DIO4CL53_ROOT"]) / "INCLUDE"]
        app = compile_module(CASES / "fall166/CHECK.PRG", includes, [], False)
        program = link_sources(app, BUILTIN_NAMES, Path(os.environ["DIO4CL53_SOURCES"]), includes)
        linked = {name[:10] for name in program["routines"] if not name.startswith("@")}
        native = {name[:10] for name in DIO_FUNCTIONS}
        self.assertEqual(len(CLIPPER), 153)
        self.assertEqual(CLIPPER - linked - native, set())
        self.assertEqual(program["library_profile"], "dio4cl53")
