"""REICOM link names and their relationship to the independent RCOOP profile."""

from pathlib import Path
import unittest

from plypper.compiler import FORMAT
from plypper.reicom import REICOM_FUNCTIONS
from plypper.runtime import Runtime, RuntimeFault


REFERENCES = Path(__file__).resolve().parents[1] / "referenz/dos"


def exports(case):
    inventory = REFERENCES / case / "erwartet/EXPORTS.TXT"
    return {tuple(line.split()) for line in inventory.read_text().splitlines()}


class ReicomTests(unittest.TestCase):
    def test_registry_matches_linker_publics_and_rcoop_overlap(self):
        symbols = exports("fall160")
        self.assertEqual({module for module, name in symbols}, {"REICOM"})
        public = {name for module, name in symbols}
        rcoop = {name for module, name in exports("fall158")}
        self.assertEqual(len(public), 44)
        self.assertEqual(public - rcoop,
                         {"RCMENU", "RCPRINT", "RCSCREEN", "RCSTRING", "RCADD", "RCSYSDB", "RCDB"})
        self.assertEqual(len(rcoop - public), 137)
        self.assertEqual({name[:10] for name in REICOM_FUNCTIONS}, public)
        for name, function in REICOM_FUNCTIONS.items():
            self.assertIs(REICOM_FUNCTIONS[name[:10]], function, name)

    def test_library_selection_and_application_link_name(self):
        routine = {"parameters": [], "code": [["CONST", "application"], ["RETURN"]]}
        vm = Runtime({"format": FORMAT, "version": 1, "entry": "", "routines": {"KANTENFARB": routine}})
        vm.library_profile = "reicom"
        self.assertIsNone(vm.invoke("RCMENU", []))
        self.assertEqual(vm.invoke("KANTENFARBE", ["W/B"]), "application")
        with self.assertRaisesRegex(RuntimeFault, "Unresolved symbol"):
            vm.invoke("_DBTABLE", [])

        vm.library_profile = "rcoop"
        self.assertIsNone(vm.invoke("_DBTABLE", []))
        with self.assertRaisesRegex(RuntimeFault, "Unresolved symbol"):
            vm.invoke("RCMENU", [])
