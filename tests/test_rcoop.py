"""Cross-check runtime registration against the external DOS linker inventory."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plypper.compiler import FORMAT
from plypper.rcoop import RCOOP_FUNCTIONS
from plypper.runtime import Runtime, RuntimeFault


class RcoopTests(unittest.TestCase):
    def test_registered_symbols_match_dos_link_map(self):
        inventory = Path(__file__).resolve().parents[1] / "referenz/dos/fall158/erwartet/EXPORTS.TXT"
        entries = [line.split() for line in inventory.read_text().splitlines()]
        self.assertEqual(len({module for module, name in entries}), 11)
        expected = {name for module, name in entries}
        self.assertEqual(len(expected), 174)
        self.assertEqual({name[:10] for name in RCOOP_FUNCTIONS}, expected)
        for name, function in RCOOP_FUNCTIONS.items():
            self.assertIs(function, RCOOP_FUNCTIONS[name[:10]], name)

    def test_rcoop_entry_requires_profile(self):
        vm = Runtime({"format": FORMAT, "version": 1, "entry": "", "routines": {}})
        vm.library_profile = "oop"
        with self.assertRaisesRegex(RuntimeFault, "Unresolved symbol"):
            vm.invoke("_DBTABLE", [])
        vm.library_profile = "rcoop"
        self.assertIsNone(vm.invoke("_DBTABLE", []))

    def test_truncated_application_symbols_resolve_in_the_rcoop_profile(self):
        routine = {"parameters": [], "code": [["CONST", "B/W"], ["RETURN"]]}
        vm = Runtime({"format": FORMAT, "version": 1, "entry": "",
                      "routines": {"SELECTCOLO": routine, "NETUSERDAT": routine}})
        vm.library_profile = "rcoop"
        self.assertEqual(vm.invoke("HELP4SYSDB", ["colors"]), "B/W")
        self.assertEqual(vm.invoke("NETUSERDATA", []), "B/W")

    def test_netuse_retries_an_exclusive_open_and_clears_neterr_on_success(self):
        def runtime():
            vm = Runtime({"format": FORMAT, "version": 1, "entry": "", "routines": {}})
            vm.library_profile = "rcoop"
            return vm

        with TemporaryDirectory() as directory:
            table = str(Path(directory).resolve() / "STORE.DBF")
            writer, reader = runtime(), runtime()
            try:
                writer.work_areas.create(table, [["NAME", "C", 10, 0]])
                writer.db_use(True, None, table, "OWNER", False, False)
                with patch.object(reader, "inkey", return_value=0) as wait:
                    self.assertFalse(reader.invoke("NETUSE", [table, "READER"]))
                    self.assertTrue(reader.invoke("NETERR", []))
                    self.assertEqual(wait.call_count, 10)
                    wait.assert_called_with(0.5)
                writer.work_areas.close_all()
                self.assertTrue(reader.invoke("NETUSE", [table, "READER"]))
                self.assertFalse(reader.invoke("NETERR", []))
            finally:
                writer.work_areas.close_all()
                reader.work_areas.close_all()
