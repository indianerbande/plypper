"""Exercise disk-full copy continuation without filling a host filesystem."""

import errno
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plypper.file_io import FileCopies, delete_files


class LimitedWriter:
    def __init__(self, stream, available):
        self.stream = stream
        self.available = available

    def __enter__(self):
        return self

    def __exit__(self, *exception):
        self.stream.close()

    def write(self, data):
        if not self.available:
            raise OSError(errno.ENOSPC, "disk full")
        written = self.stream.write(data[:self.available])
        self.available -= written
        return written


class FileDeletionTest(unittest.TestCase):
    def test_zero_attribute_mask_still_deletes_hidden_matches(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            regular = root / "regular.DAT"
            hidden = root / ".hidden.DAT"
            kept = root / "kept.TXT"
            subdir = root / "subdir.DAT"
            for file in (regular, hidden, kept):
                file.touch()
            subdir.mkdir()

            self.assertTrue(delete_files(str(root / "*.DAT"), 0))
            self.assertFalse(regular.exists())
            self.assertFalse(hidden.exists())
            self.assertTrue(kept.is_file())
            self.assertTrue(subdir.is_dir())


class CopyContinuationTest(unittest.TestCase):
    def test_resume_after_the_original_fat_volume_boundary(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source, first, second = (root / name for name in ("source.bin", "first.bin", "second.bin"))
            content = bytes(range(256)) * 750
            source.write_bytes(content)
            capacity = 160256  # DOSBox-X formatted 160 KiB FAT image
            real_open = Path.open

            def open_limited(path, *args, **kwargs):
                stream = real_open(path, *args, **kwargs)
                return LimitedWriter(stream, capacity) if path == first else stream

            copies = FileCopies()
            self.addCleanup(copies.close)
            with patch.object(Path, "open", open_limited):
                self.assertEqual(copies.copy(str(source), str(first), True), capacity)
                self.assertTrue(copies.is_open())
                self.assertEqual(copies.continue_to(str(second)), len(content) - capacity)
            self.assertFalse(copies.is_open())
            self.assertFalse(copies.close())
            self.assertEqual(first.read_bytes(), content[:capacity])
            self.assertEqual(second.read_bytes(), content[capacity:])
