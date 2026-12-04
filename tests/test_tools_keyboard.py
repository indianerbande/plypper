from datetime import datetime
import unittest
from unittest.mock import patch

from plypper.terminal import Terminal
from plypper.tool_keyboard import ToolsKeyboard


class ToolsKeyboardTest(unittest.TestCase):
    def test_alarm_wildcards_across_midnight(self):
        keyboard = ToolsKeyboard()
        with patch("plypper.tool_keyboard.datetime", wraps=datetime) as clock:
            clock.now.return_value = datetime(2026, 12, 31, 23, 59, 59)
            self.assertTrue(keyboard.schedule_alarm(70, "99:00:00"))
            keyboard.timers()
            self.assertFalse(keyboard.bios)
            clock.now.return_value = datetime(2027, 1, 1, 0, 0)
            keyboard.timers("MAIN", 7)
            keyboard.timers()
            self.assertEqual(list(keyboard.bios), [70])
            self.assertEqual((keyboard.source, keyboard.procedure, keyboard.line), ("KEYTIME", "MAIN", 7))
            clock.now.return_value = datetime(2027, 1, 1, 1, 0)
            keyboard.timers()
            self.assertEqual(list(keyboard.bios), [70, 70])
            self.assertFalse(keyboard.schedule_alarm())
            self.assertIsNone(keyboard.alarm)

    def test_host_lock_keys_and_physical_translation(self):
        terminal = Terminal()
        keys = terminal.tools_keyboard
        keys.set_translation(0x1e61, 0x3062)
        keys.set_translation(0x2e63, -1)
        self.assertEqual(list(terminal.read_events(("caps-lock", "a", "c", "num-lock"))), [("b", 98)])
        self.assertEqual(keys.status, 96)
        self.assertEqual(keys.history_bytes(), b"b0")
        terminal.send_keys("a" + chr(30))
        self.assertEqual(terminal.poll_event(), ("a", 97))


if __name__ == "__main__":
    unittest.main()
