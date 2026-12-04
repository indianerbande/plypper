"""Every OOP symbol measured in the DOS link map must be callable by its DOS name."""

from pathlib import Path
import unittest

from plypper.oop_library import OOP_FUNCTIONS
from plypper.runtime import BUILTIN_NAMES


class OopExportsTest(unittest.TestCase):
    def test_registered_names_match_blinker_map(self):
        fixture = Path(__file__).resolve().parents[1] / "referenz/dos/fall150/erwartet/EXPORTS.TXT"
        exports = set(fixture.read_text().splitlines())
        self.assertEqual(exports, {name[:10] for name in OOP_FUNCTIONS})
        self.assertLessEqual(exports, BUILTIN_NAMES)
        for name, handler in OOP_FUNCTIONS.items():
            with self.subTest(name=name):
                self.assertIs(OOP_FUNCTIONS[name[:10]], handler)
