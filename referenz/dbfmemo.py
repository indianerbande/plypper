#!/usr/bin/env python3
"""Compare DBFMEMO over DBFNTX with CA-Clipper, including file exchange."""

import argparse
from functools import partial
import os
from pathlib import Path
import struct
from tempfile import TemporaryDirectory

from abnahme import compare
from dbfndx import copy_files, original as run_original, port
from dos.dio_exports import exports
from dos.lauf import LOCAL, PORTABLE, ROOT
from programm import dbf_layout


READ = ROOT / "fall213"
UPDATE = ROOT / "fall214"
FILES = ("ITEMS.DBF", "ITEMS.FPT", "BYCODE.NTX")
SEED_FILES = FILES + ("NOTES.DBF", "NOTES.DBV")
LIBRARIES = ("DBFMEMO.LIB", "LLIBCE.LIB")
original = partial(run_original, files=SEED_FILES, libraries=LIBRARIES)


def compare_dbf(path, expected):
    def records(file):
        kind, count, header, size, fields, body = dbf_layout(file)
        # Compare record markers and ordinary fields. Each runtime can pick
        # different memo block numbers for the same text.
        return (kind, count, header, size, fields,
                [body[start:start + size - 10] for start in range(0, count * size, size)])

    compare(path.name + " record layout", records(path), records(expected))


def check_flex(path):
    header = path.read_bytes()[:1024]
    compare(path.name + " block size", struct.unpack_from(">H", header, 6)[0], 64)
    compare(path.name + " FlexFile signature", header[512:522], b"FlexFile3\x03")


def check_read(library_dir, emulator, fresh):
    expected = READ / "erwartet"
    seed = original(library_dir, emulator, READ) if fresh else expected
    trace = (expected / "RESULT.TXT").read_bytes()
    memos = (expected / "MEMOS.BIN").read_bytes()

    def check(label, work):
        compare(label + " seek trace", (work / "RESULT.TXT").read_bytes(), trace)
        compare(label + " complete FPT text", (work / "MEMOS.BIN").read_bytes(), memos)
        compare(label + " direct memo output", (work / "DISPLAY.TXT").read_bytes(),
                (expected / "DISPLAY.TXT").read_bytes())
        compare_dbf(work / "ITEMS.DBF", expected / "ITEMS.DBF")
        compare_dbf(work / "NOTES.DBF", expected / "NOTES.DBF")
        check_flex(work / "ITEMS.FPT")
        check_flex(work / "NOTES.DBV")

    check("DOS seed", seed)
    dos_on_plypper = None
    with TemporaryDirectory(prefix="plypper-fall213-") as directory:
        root = Path(directory)
        reader, writer = root / "reader", root / "writer"
        reader.mkdir()
        writer.mkdir()
        copy_files(seed, reader, SEED_FILES)
        port(READ, reader, expected)
        check("Plypper reads DOS FPT/NTX and DBV", reader)
        for name in SEED_FILES:
            compare(name + " unchanged on read", (reader / name).read_bytes(), (seed / name).read_bytes())

        port(READ, writer, expected)
        check("Plypper creates FPT/NTX and DBV", writer)
        if fresh:
            check("DOS reads Plypper FPT/NTX and DBV", original(library_dir, emulator, READ, inputs=writer))
            dos_on_plypper = original(library_dir, emulator, UPDATE, inputs=writer)
    print("Fall 213 bestanden.", flush=True)
    return seed, dos_on_plypper


def check_update(library_dir, emulator, fresh, seed, dos_on_plypper):
    expected = UPDATE / "erwartet"
    dos_update = original(library_dir, emulator, UPDATE, inputs=seed) if fresh else expected
    trace = (expected / "RESULT.TXT").read_bytes()
    reopened = (expected / "REOPEN.TXT").read_bytes()
    memos = (expected / "MEMOS.BIN").read_bytes()

    def check(label, work, expected_trace):
        compare(label + " seek trace", (work / "RESULT.TXT").read_bytes(), expected_trace)
        compare(label + " complete memo bytes", (work / "MEMOS.BIN").read_bytes(), memos)
        compare_dbf(work / "ITEMS.DBF", expected / "ITEMS.DBF")
        check_flex(work / "ITEMS.FPT")

    check("DOS updates FPT and NTX", dos_update, trace)
    if dos_on_plypper is not None:
        check("DOS updates Plypper FPT and NTX", dos_on_plypper, trace)
    with TemporaryDirectory(prefix="plypper-fall214-") as directory:
        root = Path(directory)
        reader, writer = root / "reader", root / "writer"
        reader.mkdir()
        writer.mkdir()
        copy_files(seed, reader, ("NOTES.DBF", "NOTES.DBV"))
        copy_files(dos_update, reader, FILES)
        port(READ, reader, READ / "erwartet")
        check("Plypper reads DOS updates", reader, reopened)

        copy_files(seed, writer, SEED_FILES)
        port(UPDATE, writer, expected)
        check("Plypper updates DOS FPT and NTX", writer, trace)
        if fresh:
            readback = original(library_dir, emulator, READ, inputs=writer)
            check("DOS reads Plypper updates", readback, reopened)
    print("Fall 214 bestanden.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dos", action="store_true", help="repeat the original DOS comparisons")
    parser.add_argument("--emulator", type=Path, default=os.environ.get("DOSBOX_X", PORTABLE))
    args = parser.parse_args()
    library_dir = Path(os.environ.get("DBFMEMO_ROOT", LOCAL / "dbfmemo")) / "LIB"
    if args.dos:
        compare("DBFMEMO exports", exports(library_dir / "DBFMEMO.LIB"),
                (READ / "erwartet" / "EXPORTS.TXT").read_text().splitlines())
    seed, dos_on_plypper = check_read(library_dir, args.emulator, args.dos)
    check_update(library_dir, args.emulator, args.dos, seed, dos_on_plypper)


if __name__ == "__main__":
    main()
