"""Generate the blank, deterministic 1.44 MiB FAT12 diskette for case 143."""

import struct


def create_diskette(path):
    data = bytearray(2880 * 512)
    data[:11] = b"\xeb\x3c\x90PLYPPER "
    struct.pack_into("<HBHBHHBHHHII", data, 11, 512, 1, 1, 2, 224, 2880, 0xf0, 9, 18, 2, 0, 0)
    data[38] = 0x29
    struct.pack_into("<I", data, 39, 0x1234abcd)
    data[43:62] = b"NO NAME    FAT12   "
    data[510:512] = b"\x55\xaa"
    for sector in (1, 10):
        data[sector * 512:sector * 512 + 3] = b"\xf0\xff\xff"
    # Distinct unallocated sector data exercises both halves of DISKCHECK.
    struct.pack_into("<HHHH", data, 36 * 512, 0xfffe, 0x8047, 0x30, 0x91ab)
    struct.pack_into("<HH", data, 2846 * 512, 0xabba, 0xfe10)
    struct.pack_into("<HH", data, len(data) - 4, 0x7d52, 0x13)
    path.write_bytes(data)


def diskette_label(path):
    with path.open("rb") as stream:
        stream.seek(43)
        boot_label = stream.read(11)
        stream.seek(19 * 512)
        return boot_label + stream.read(12)
