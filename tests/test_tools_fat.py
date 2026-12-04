import os
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

from plypper.file_io import FileSearch
from plypper.tool_fat import disk_check, image_query, set_volume
from referenz.dos.fat_image import create_diskette


class FatVolumeTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.image = Path(temporary.name) / "drive.img"
        mapping = patch.dict(os.environ, {"PLYPPER_FAT_A": str(self.image)})
        mapping.start()
        self.addCleanup(mapping.stop)

    def test_read_only_image_and_missing_mapping(self):
        create_diskette(self.image)
        expected = self.image.read_bytes()
        self.image.chmod(0o444)
        self.addCleanup(self.image.chmod, 0o600)
        self.assertTrue(image_query("A", "ready"))
        self.assertFalse(image_query("A", "ready", writable=True))
        self.assertFalse(set_volume("A:LOCKED"))
        self.assertEqual(self.image.read_bytes(), expected)
        with patch.dict(os.environ, {"PLYPPER_FAT_A": ""}):
            self.assertFalse(set_volume("A:UNBOUND"))
            self.assertEqual(disk_check("A"), -1)

    def test_invalid_images_are_preserved(self):
        create_diskette(self.image)
        for offset, value in ((11, b"\0\0"), (17, b"\0\0"), (512, b"bad")):
            with self.subTest(offset=offset):
                data = bytearray(self.image.read_bytes())
                previous = data[offset:offset + len(value)]
                data[offset:offset + len(value)] = value
                self.image.write_bytes(data)
                set_volume("A:INVALID")
                self.assertEqual(self.image.read_bytes(), data)
                self.assertEqual(disk_check("A", 1), -1)
                data[offset:offset + len(value)] = previous
                self.image.write_bytes(data)

    def test_fat16_root_with_an_existing_file(self):
        data = bytearray(8192 * 512)
        data[:11] = b"\xeb\x3c\x90PLYPPER "
        struct.pack_into("<HBHBHHBHHHII", data, 11, 512, 1, 1, 2, 512, 8192, 0xf8, 32, 32, 2, 0, 0)
        data[38] = 0x29
        data[43:62] = b"NO NAME    FAT16   "
        data[510:512] = b"\x55\xaa"
        for sector in (1, 33):
            data[sector * 512:sector * 512 + 4] = b"\xf8\xff\xff\xff"
        root = 65 * 512
        data[root:root + 12] = b"EXISTINGTXT\x20"
        self.image.write_bytes(data)

        self.assertFalse(set_volume("A:FAT16"))
        contents = self.image.read_bytes()
        self.assertEqual(contents[43:54], b"FAT16      ")
        self.assertEqual(contents[root:root + 32], data[root:root + 32])
        self.assertEqual(contents[root + 32:root + 44], b"FAT16      \x08")
        self.assertEqual(image_query("A", "drive"), 3)
        self.assertEqual(FileSearch().seek(r"A:\*.*", 8), "FAT16   .")
        set_volume("A:")
        self.assertEqual(self.image.read_bytes()[root + 32], 0xe5)
