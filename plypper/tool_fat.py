"""Clipper Tools volume operations on explicitly mapped FAT12/16 image files."""

from contextlib import contextmanager
from datetime import datetime
from fnmatch import fnmatchcase
import os
from pathlib import Path
import re
import stat
import struct

from .locking import claim
from .numeric import NUMERIC_TYPES


def mapped_image(drive):
    if not isinstance(drive, str) or not re.fullmatch(r"[a-zA-Z](?::.*)?", drive):
        return None
    name = os.environ.get("PLYPPER_FAT_" + drive[0].upper())
    return Path(name) if name else None


class FatImage:
    def __init__(self, stream):
        self.stream = stream
        boot = stream.read(512)
        if len(boot) != 512 or boot[510:] != b"\x55\xaa":
            raise ValueError("Missing FAT boot sector")
        self.boot = boot
        self.sector, cluster, reserved, fats, self.entries, count, media, fat_size = (
            struct.unpack_from("<HBHBHHBH", boot, 11)
        )
        self.count = count or struct.unpack_from("<I", boot, 32)[0]
        self.root = (reserved + fats * fat_size) * self.sector
        self.root_size = self.entries * 32
        if (self.sector not in (512, 1024, 2048, 4096) or not cluster or cluster & (cluster - 1)
                or not reserved or fats not in (1, 2) or not fat_size or not self.entries):
            raise ValueError("Unsupported FAT layout")
        self.length = self.count * self.sector
        data_start = self.root + ((self.root_size + self.sector - 1) // self.sector) * self.sector
        clusters = (self.length - data_start) // (cluster * self.sector)
        fat_bits = 12 if clusters < 4085 else 16
        if (not 0 < clusters < 65525 or fat_size * self.sector * 8 < (clusters + 2) * fat_bits
                or self.length != os.fstat(stream.fileno()).st_size):
            raise ValueError("Invalid FAT image size")
        self.clusters = clusters
        self.cluster_size = cluster * self.sector
        self.fat_bits = fat_bits
        self.fat_offset = reserved * self.sector
        self.fat_size = fat_size * self.sector
        self.media = media
        stream.seek(reserved * self.sector)
        if media < 0xf0 or stream.read(3) != bytes([media, 255, 255]):
            raise ValueError("Invalid first allocation table")

    def capacity(self, free=False):
        if not free:
            return self.clusters * self.cluster_size
        self.stream.seek(self.fat_offset)
        fat = self.stream.read(self.fat_size)
        available = 0
        for number in range(2, self.clusters + 2):
            offset = number * self.fat_bits // 8
            entry = int.from_bytes(fat[offset:offset + 2], "little")
            if self.fat_bits == 12:
                entry = entry >> 4 if number & 1 else entry & 0x0fff
            if entry == 0:
                available += self.cluster_size
        return available

    def query(self, name):
        if name == "ready":
            return True
        if name == "size":
            return self.capacity()
        if name == "free":
            return self.capacity(free=True)
        if name == "media":
            return self.media
        if name == "serial":
            return struct.unpack_from("<I", self.boot, 39)[0] if self.boot[38] == 0x29 else -1
        if name == "drive":
            return 3 if self.media == 0xf8 else 2
        if name == "floppy":
            return {160: 1, 180: 1, 320: 1, 360: 1, 720: 3, 1200: 2, 1440: 4, 2880: 5}.get(
                self.length // 1024, 0)
        raise ValueError("Unknown image query")

    def labels(self):
        self.stream.seek(self.root)
        directory = self.stream.read(self.root_size)
        free = None
        for offset in range(0, len(directory), 32):
            entry = directory[offset:offset + 32]
            if entry[0] in (0, 0xe5):
                if free is None:
                    free = offset
                if not entry[0]:
                    break
            elif entry[11] == 8:
                return offset, entry, free
        return None, None, free

    def change_label(self, value):
        offset, entry, free = self.labels()
        raw = value[:11].ljust(11, b" ")
        # When a longer request collides with its already truncated FCB
        # spelling, CT deletes the old entry but cannot create another.
        remove = not value or (entry and len(value) > 11 and raw == entry[:11])
        if remove and entry is None:
            return
        if entry is None:
            if free is None:
                return
            offset = free
            self.stream.seek(self.root + offset)
            entry = self.stream.read(32)
        new = bytearray(32)
        if remove:
            new[:] = entry
            new[0] = 0xe5
        else:
            new[:12] = raw + b"\x08"
            now = datetime.now()
            date = ((min(2107, max(1980, now.year)) - 1980) << 9) | now.month << 5 | now.day
            stamp = now.hour << 11 | now.minute << 5 | now.second // 2
            struct.pack_into("<HH", new, 22, stamp, date)
        edits = [(self.root + offset, entry, new)]
        if self.boot[38] == 0x29:
            edits.append((43, self.boot[43:54], b"NO NAME    " if remove else raw))
        try:
            for address, _, content in edits:
                self.stream.seek(address)
                self.stream.write(content)
            self.stream.flush()
            os.fsync(self.stream.fileno())
        except OSError:
            for address, original, _ in edits:
                self.stream.seek(address)
                self.stream.write(original)
            raise

    def checksum(self, sectors):
        limit = self.capacity() // self.sector
        if not 0 <= sectors <= limit:
            return -1
        remaining = (sectors or limit) * self.sector
        self.stream.seek(0)
        low = high = 0
        while remaining:
            block = self.stream.read(min(remaining, 65536))
            if not block or len(block) % 4:
                return -1
            for first, second in struct.iter_unpack("<HH", block):
                low += first
                high += second
            remaining -= len(block)
        return (high & 0xffff) << 16 | (low & 0xffff)


@contextmanager
def open_image(path, *, writable=False):
    if path is None or not path.is_file():
        raise ValueError("Missing FAT image mapping")
    with path.open("r+b" if writable else "rb") as stream:
        mode = os.fstat(stream.fileno()).st_mode
        if not stat.S_ISREG(mode) or writable and not (mode & 0o222):
            raise ValueError("Not a writable regular image")
        if not claim(stream, shared=not writable, wait=True):
            raise OSError("Could not lock image")
        yield FatImage(stream)


def image_query(drive, name, *, writable=False, missing=0):
    try:
        with open_image(mapped_image(drive), writable=writable) as image:
            return image.query(name)
    except (OSError, ValueError):
        return {"ready": False, "serial": -1}.get(name, missing)


def set_volume(value=None, *, report_error=None):
    if report_error is not None:
        report_error(0)
    if not isinstance(value, str) or not re.match(r"^[A-Za-z]:", value):
        return False
    label = value[2:].lstrip("\\/")
    if any(ch in label for ch in "*?\0"):
        return False
    label = label[:8] + ("." + label[8:].lstrip(".") if len(label) > 8 else "")
    label = label.replace(" ", "").upper()
    try:
        with open_image(mapped_image(value), writable=True) as image:
            image.change_label(label.encode("cp437"))
            if report_error is not None:
                report_error(6)
    except (OSError, ValueError):
        if report_error is not None:
            report_error(5 if mapped_image(value) else 15)
    # CT53 returns .F. on the mounted FAT image even after changing it.
    return False


def find_label(mask):
    pathname = mask[2:].replace("/", "\\").removeprefix("\\")
    if "\\" in pathname:
        return None
    try:
        with open_image(mapped_image(mask)) as image:
            _, entry, _ = image.labels()
    except (OSError, ValueError):
        return None
    if entry is None:
        return None
    stem = entry[:8].decode("cp437")
    suffix = entry[8:11].decode("cp437").rstrip()
    short = stem.rstrip() + ("." + suffix if suffix else "")
    pattern = (pathname or "*.*").upper()
    if not fnmatchcase(short, pattern) and not (not suffix and fnmatchcase(short + ".", pattern)):
        return None
    time, date = struct.unpack_from("<HH", entry, 22)
    try:
        modified = datetime(1980 + (date >> 9), (date >> 5) & 15, date & 31, time >> 11,
                            (time >> 5) & 63, (time & 31) * 2)
    except ValueError:
        modified = datetime(1980, 1, 1)
    return stem + "." + suffix, 8, 0, modified


def disk_check(drive=None, sectors=0, *, report_error=None):
    if report_error is not None:
        report_error(0)
    try:
        with open_image(mapped_image(drive)) as image:
            return image.checksum(int(sectors) if type(sectors) in NUMERIC_TYPES else 0)
    except (OSError, ValueError):
        return -1
