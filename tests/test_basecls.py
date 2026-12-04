from pathlib import Path
import unittest

from plypper.basecls import BASECLS_FUNCTIONS
from plypper.compiler import FORMAT
from plypper.runtime import Cell, Runtime
from plypper.terminal import GraphicsPointer, Terminal


class BaseclsTests(unittest.TestCase):
    def test_registered_names_match_the_archived_additions(self):
        inventory = Path(__file__).resolve().parents[1] / "referenz/dos/fall188/erwartet/ADDED.TXT"
        names = {line.split()[1].upper() for line in inventory.read_text().splitlines()}
        self.assertEqual(set(BASECLS_FUNCTIONS), names)

    def test_mouse_reports_position_buttons_and_enabled_events(self):
        terminal = Terminal()
        runtime = Runtime({
            "format": FORMAT, "version": 1, "entry": "MAIN", "routines": {},
            "library_profile": "basecls", "basecls_mouse": True,
        }, terminal)
        runtime.invoke("MOUSTART", [127])
        terminal.text_pointer_handler(GraphicsPointer(24, 16, 1))
        row, col = Cell(-1), Cell(-1)
        runtime.invoke("MOUGETPOSI", [row, col])
        self.assertEqual((row.value, col.value), (2, 3))
        self.assertEqual(runtime.invoke("MOUBUTTONS", [1]), 1)
        self.assertEqual(runtime.invoke("MOUGETEVEN", []), 3)
        self.assertEqual((runtime.invoke("MOUROW", []), runtime.invoke("MOUCOL", [])), (2, 3))

        runtime.invoke("MOUEVENT", [0])
        terminal.text_pointer_handler(GraphicsPointer(32, 16, 0))
        self.assertEqual(runtime.invoke("MOUNUMEVEN", []), 0)
        self.assertEqual(runtime.invoke("MOUBUTTONS", [1]), 0)

        runtime.invoke("MOUEVENT", [1])
        terminal.text_pointer_handler(GraphicsPointer(32, 16, 2))
        self.assertEqual(runtime.invoke("MOUGETEVEN", []), 8)
        self.assertEqual(runtime.invoke("MOU_BUTTON", [2]), 1)


if __name__ == "__main__":
    unittest.main()
