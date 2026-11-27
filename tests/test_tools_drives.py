"""Storage paths exercised without a physical floppy drive."""

from pathlib import PureWindowsPath
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from plypper import tool_drives, tool_system


class FloppyProfilesTest(unittest.TestCase):
    @patch("plypper.tool_system.inserted_floppy", return_value=(5, 0))
    @patch("plypper.tool_system.floppy_formats", return_value=(5, 2))
    @patch("plypper.tool_system.host_drive_type", return_value=tool_system.DRIVE_REMOVABLE)
    @patch("plypper.tool_system.disk_path", return_value=PureWindowsPath("A:/"))
    def test_drive_capability_and_current_media_are_independent(self, path, drive, formats, inserted):
        self.assertEqual(tool_system.floppy_type("a:"), 4)
        self.assertEqual(tool_system.disk_type("a:"), 0xF9)
        formats.assert_called_once_with("A:")
        inserted.assert_called_once_with("A:")

    @patch("plypper.tool_system.volume_control", return_value=(0, 19))
    @patch("plypper.tool_system.inserted_floppy", return_value=(2, 0))
    @patch("plypper.tool_system.host_drive_type", return_value=tool_system.DRIVE_REMOVABLE)
    @patch("plypper.tool_system.disk_path", return_value=PureWindowsPath("A:/"))
    def test_bios_writability_uses_device_status_and_read_clears_it(self, path, drive, inserted, control):
        system = tool_system.SystemTools()
        self.assertFalse(system.ready("A", False, writable=True))
        self.assertEqual(system.disk_status, 3)
        control.assert_called_once_with("A:", tool_drives.IOCTL_DISK_IS_WRITABLE)
        self.assertTrue(system.ready("A", False))
        self.assertEqual(system.disk_status, 0)
        inserted.return_value = 0, 21
        self.assertFalse(system.ready("A", False))
        self.assertEqual(system.disk_status, 0x80)


class WindowsStorageInterfacesTest(unittest.TestCase):
    def test_counts_multiple_interfaces_and_empty_lists(self):
        interface = tool_drives.GUID_DEVINTERFACE_DISK
        for data, expected in (("first\0second\0FIRST\0\0", 2), ("\0", 0)):
            with self.subTest(expected=expected):
                def list_size(size, *_):
                    size._obj.value = len(data)
                    return 0

                def list_devices(guid, device, buffer, count, flags):
                    buffer[:count] = data
                    return 0

                cfg = SimpleNamespace(
                    CM_Get_Device_Interface_List_SizeW=list_size,
                    CM_Get_Device_Interface_ListW=list_devices,
                )
                with patch.object(tool_drives.ctypes, "windll", SimpleNamespace(cfgmgr32=cfg), create=True):
                    self.assertEqual(tool_drives.windows_device_count(interface), expected)


if __name__ == "__main__":
    unittest.main()
