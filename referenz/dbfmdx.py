#!/usr/bin/env python3
"""Compare MDX tags, seeks, maintenance, and memo exchange with CA-Clipper."""

import argparse
from functools import partial
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from abnahme import compare
from dbfndx import compare_items, copy_files, original as run_original, port
from dos.dio_exports import exports
from dos.lauf import LOCAL, PORTABLE, ROOT


READ = ROOT / "fall211"
UPDATE = ROOT / "fall212"
FILES = ("ITEMS.DBF", "ITEMS.MDX", "LOOKUP.MDX")
MEMOS = ("NOTES.DBF", "NOTES.DBT", "NOTES.MDX")
TAG_FILES = ("DEMO.DBF", "DEMO.MDX")
LIBRARIES = ("DBFMDX.LIB", "LLIBCE.LIB")
original = partial(run_original, files=FILES, libraries=LIBRARIES)


def check_read(library_dir, emulator, fresh):
    expected = READ / "erwartet"
    seed = original(library_dir, emulator, READ) if fresh else expected
    compare_items("Original MDX", seed, expected)
    with TemporaryDirectory(prefix="plypper-fall211-") as directory:
        root = Path(directory)
        reader, writer = root / "reader", root / "writer"
        reader.mkdir()
        writer.mkdir()
        copy_files(seed, reader, FILES)
        port(READ, reader, expected)
        compare_items("Plypper reads DOS MDX", reader, expected)
        for name in FILES:
            compare(name + " unchanged on read", (reader / name).read_bytes(), (seed / name).read_bytes())

        port(READ, writer, expected)
        compare_items("Plypper creates MDX", writer, expected)
        if fresh:
            readback = original(library_dir, emulator, READ, inputs=writer)
            compare_items("DOS reads Plypper MDX", readback, expected)
    print("Fall 211 bestanden.", flush=True)
    return seed


def check_update(library_dir, emulator, fresh, seed):
    expected = UPDATE / "erwartet"
    dos_update = original(library_dir, emulator, UPDATE, inputs=seed) if fresh else expected
    compare_items("Original MDX updates", dos_update, expected)
    with TemporaryDirectory(prefix="plypper-fall212-") as directory:
        work = Path(directory)
        copy_files(seed, work, FILES)
        port(UPDATE, work, expected)
        compare_items("Plypper updates DOS MDX", work, expected)
        if fresh:
            actual = original(library_dir, emulator, READ, inputs=work)
            reference = original(library_dir, emulator, READ, inputs=dos_update)
            compare_items("DOS reads the updated MDX tags", actual, reference)
    print("Fall 212 bestanden.", flush=True)


def check_memos(library_dir, emulator, fresh):
    expected = UPDATE / "erwartet"

    def check(label, work):
        compare(label, (work / "RESULT.TXT").read_bytes(), (expected / "MEMO.TXT").read_bytes())

    with TemporaryDirectory(prefix="plypper-mdx-memo-") as directory:
        work = Path(directory)
        port(UPDATE, work, expected, source="MEMO.PRG", compile_log="MEMO.LOG")
        check("Plypper writes indexed dBASE IV DBT table", work)
        if fresh:
            readback = original(library_dir, emulator, UPDATE, source="MEMO.PRG", inputs=work, files=MEMOS)
            check("DOS reads Plypper DBT/MDX", readback)
            dos_memos = original(library_dir, emulator, UPDATE, source="MEMO.PRG")
            check("DOS creates DBT/MDX", dos_memos)
            copy_files(dos_memos, work, MEMOS)
            port(UPDATE, work, expected, source="MEMO.PRG", compile_log="MEMO.LOG")
            check("Plypper reads DOS DBT/MDX", work)
    print("DBT- und MDX-Dateiaustausch bestanden.", flush=True)


def check_tag_ops(library_dir, emulator, fresh):
    expected = UPDATE / "erwartet"
    trace = (expected / "TAGOPS.TXT").read_bytes()
    with TemporaryDirectory(prefix="plypper-mdx-tags-") as directory:
        work = Path(directory)
        port(UPDATE, work, expected, source="TAGOPS.PRG", compile_log="TAGOPS.LOG")
        compare("Plypper drops MDX tags", (work / "RESULT.TXT").read_bytes(), trace)
        if fresh:
            dos = original(library_dir, emulator, UPDATE, source="TAGOPS.PRG")
            compare("DOS drops MDX tags", (dos / "RESULT.TXT").read_bytes(), trace)
            readback = original(library_dir, emulator, UPDATE, source="TAGOPS.PRG", inputs=work, files=TAG_FILES)
            compare("DOS opens the empty Plypper MDX", (readback / "RESULT.TXT").read_bytes(),
                    trace.splitlines(keepends=True)[-1])
    print("Löschen von MDX-Tags geprüft.", flush=True)


def check_detached_tag(library_dir, emulator, fresh, seed):
    expected = UPDATE / "erwartet"
    trace = (expected / "DETACH.TXT").read_bytes()
    if fresh:
        dos = original(library_dir, emulator, UPDATE, source="DETACH.PRG", inputs=seed)
        compare("DOS reindexes a previously detached tag", (dos / "RESULT.TXT").read_bytes(), trace)
    with TemporaryDirectory(prefix="plypper-mdx-detach-") as directory:
        work = Path(directory)
        copy_files(seed, work, FILES)
        port(UPDATE, work, expected, source="DETACH.PRG", compile_log="DETACH.LOG")
        compare("Plypper reindexes a previously detached tag", (work / "RESULT.TXT").read_bytes(), trace)
    print("REINDEX nach Abhängen eines MDX-Tags geprüft.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dos", action="store_true", help="repeat the original DOS comparisons")
    parser.add_argument("--emulator", type=Path, default=os.environ.get("DOSBOX_X", PORTABLE))
    args = parser.parse_args()
    library_dir = Path(os.environ.get("DBFMDX_ROOT", LOCAL / "dbfmdx")) / "LIB"
    if args.dos:
        compare("DBFMDX exports", exports(library_dir / "DBFMDX.LIB"),
                (READ / "erwartet" / "EXPORTS.TXT").read_text().splitlines())
    seed = check_read(library_dir, args.emulator, args.dos)
    check_update(library_dir, args.emulator, args.dos, seed)
    check_memos(library_dir, args.emulator, args.dos)
    check_tag_ops(library_dir, args.emulator, args.dos)
    check_detached_tag(library_dir, args.emulator, args.dos, seed)


if __name__ == "__main__":
    main()
