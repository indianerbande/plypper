"""DIO archive coverage, source linking and per-runtime window colors."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from plypper.compiler import FORMAT, LinkError, compile_module
from plypper.dio import DIO_FUNCTIONS
from plypper.dio52 import DIOLIB52_FUNCTIONS, DIO52_FUNCTIONS
from plypper.dio_link import MODULES, link_sources
from plypper.runtime import BUILTIN_NAMES, Cell, Runtime, RuntimeFault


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

    def test_52_archive_delta_and_profile_isolation(self):
        rows = (CASES / "fall168/erwartet/EXPORTS.TXT").read_text().splitlines()
        exports = {tuple(row.split()) for row in rows}
        later = {tuple(row) for row in PUBLICS}
        self.assertEqual(len(exports), 161)
        self.assertFalse(later - exports)
        extra = {("DIORTNS", "CURSORSTAT"), ("DIORTNS", "CHECKID"), ("DIOMENU", "MENUITEM"),
                 ("DIOMENU", "SUBLEVEL"), ("DIOMENU", "POPLEVEL")}
        self.assertEqual(exports - later, extra)
        native = {name[:10] for name in DIO52_FUNCTIONS}
        self.assertEqual(len(native), 61)
        self.assertTrue(native <= {name for _, name in exports})
        vm = Runtime({"format": FORMAT, "version": 1, "entry": "", "routines": {}, "library_profile": "dio4cl53"})
        for _, name in extra:
            with self.subTest(name=name), self.assertRaisesRegex(RuntimeFault, "Unresolved symbol"):
                vm.invoke(name, [])
        vm.library_profile = "dio4cl52"
        with self.assertRaisesRegex(ValueError, "at least 75 bytes"):
            vm.invoke("CHECKID", ["short"])

    def test_wcl30_archive_delta_and_native_trim(self):
        def inventory(case):
            rows = (CASES / case / "erwartet/EXPORTS.TXT").read_text().splitlines()
            return {tuple(row.split()) for row in rows}

        original, later = inventory("fall174"), inventory("fall168")
        self.assertEqual(len(original), 143)
        self.assertEqual(len({module for module, _ in original}), 15)
        self.assertEqual(original - later, {("DIOCALC", "ZERORTRIM")})
        self.assertEqual(later - original, {row for row in later if row[0] in ("DIODIR", "DIOGETS")}
                         | {("DIOCALC", "ZEROTRIM")})
        native = {name[:10] for name in DIOLIB52_FUNCTIONS}
        self.assertEqual(len(native), 61)
        self.assertTrue(native <= {name for _, name in original})
        vm = Runtime({"format": FORMAT, "version": 1, "entry": "", "routines": {}, "library_profile": "diolib52"})
        value = Cell("100.00")
        self.assertEqual(vm.invoke("ZERORTRIM", [value]), "100.")
        self.assertEqual(value.value, "100.")
        with self.assertRaisesRegex(RuntimeFault, "Unresolved symbol"):
            vm.invoke("ZEROTRIM", ["100"])
        for profile in ("dio4cl52", "dio4cl53"):
            vm.library_profile = profile
            with self.subTest(profile=profile), self.assertRaisesRegex(RuntimeFault, "Unresolved symbol"):
                vm.invoke("ZERORTRIM", ["100"])

    def test_dioclip5_shares_the_wcl30_export_inventory(self):
        older = (CASES / "fall174/erwartet/EXPORTS.TXT").read_text()
        fax = (CASES / "fall179/erwartet/EXPORTS.TXT").read_text()
        self.assertEqual(fax, older)
        vm = Runtime({"format": FORMAT, "version": 1, "entry": "", "routines": {}, "library_profile": "dioclip5"})
        self.assertIs(vm.invoke("READMODAL", [[]]), False)
        text = Cell("1.020")
        self.assertEqual(vm.invoke("ZERORTRIM", [text]), "1.02")
        self.assertEqual(text.value, "1.02")
        with self.assertRaisesRegex(RuntimeFault, "Unresolved symbol"):
            vm.invoke("ZEROTRIM", ["100"])

    @unittest.skipUnless(os.getenv("DIOLIB52_SOURCES") and os.getenv("DIO4CL53_ROOT"),
                         "requires WCL 3.0 DIO sources and Clipper headers")
    def test_wcl30_source_link_covers_archive(self):
        includes = [Path(os.environ["DIO4CL53_ROOT"]) / "INCLUDE"]
        source = Path(os.environ["DIOLIB52_SOURCES"])
        app = compile_module(CASES / "fall176/CHECK.PRG", includes, [], False)
        for profile, case in (("diolib52", "fall174"), ("dioclip5", "fall179")):
            with self.subTest(profile=profile):
                program = link_sources(app, BUILTIN_NAMES, source, includes, profile=profile)
                rows = (CASES / case / "erwartet/EXPORTS.TXT").read_text().splitlines()
                exports = {name for _, name in map(str.split, rows) if name.isupper()}
                self.assertEqual(len(exports), 140)
                self.assertEqual(program["library_profile"], profile)
                names = {name[:10] for name in program["routines"] if not name.startswith("@")}
                self.assertTrue(exports <= names.union(name[:10] for name in DIOLIB52_FUNCTIONS))
                self.assertFalse({"VALIDDIR", "READMODAL", "ZEROTRIM"} & names)
        with TemporaryDirectory() as directory:
            caller = Path(directory) / "MAIN.PRG"
            caller.write_text('FUNCTION Main()\nRETURN ZeroTrim("5.1000")\n')
            with self.assertRaisesRegex(LinkError, "ZEROTRIM"):
                link_sources(compile_module(caller, [], [], False), BUILTIN_NAMES, source, includes, profile="diolib52")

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
            app.write_text('FUNCTION Main()\nRETURN CheckID(Space(75))\n')
            with self.assertRaisesRegex(LinkError, "CHECKID"):
                link_sources(compile_module(app, [], [], False), BUILTIN_NAMES, root, [])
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

    @unittest.skipUnless(os.getenv("DIO4CL52_SOURCES") and os.getenv("DIO4CL53_ROOT"),
                         "requires WCL 3.1 DIO sources and Clipper headers")
    def test_52_source_link_and_menu_returns(self):
        includes = [Path(os.environ["DIO4CL53_ROOT"]) / "INCLUDE"]
        source = Path(os.environ["DIO4CL52_SOURCES"])
        app = compile_module(CASES / "fall166/CHECK.PRG", includes, [], False)
        program = link_sources(app, BUILTIN_NAMES, source, includes, profile="dio4cl52")
        names = {name[:10] for name in program["routines"] if not name.startswith("@")}
        names.update(name[:10] for name in DIO52_FUNCTIONS)
        archive = (CASES / "fall168/erwartet/EXPORTS.TXT").read_text().splitlines()
        clipper = {line.split()[1] for line in archive if line.split()[1].isupper()}
        self.assertEqual(len(clipper), 158)
        self.assertTrue(clipper <= names)
        vm = Runtime(program)
        self.assertEqual(vm.library_profile, "dio4cl52")
        self.assertIsNone(vm.invoke("MENUINIT", []))
        self.assertEqual(vm.invoke("SUBLEVEL", [2]), "@")
        self.assertEqual(vm.invoke("MENUITEM", ["OPEN", "Open", "", 4]), "M_M")
        self.assertEqual(vm.invoke("MENUITEM", ["EXIT", "Exit", ""]), "U")
        self.assertEqual(vm.invoke("POPLEVEL", []), "")
        self.assertIsNone(vm.invoke("POPLEVEL", []))
