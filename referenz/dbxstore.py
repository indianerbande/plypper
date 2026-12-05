#!/usr/bin/env python3
"""Compare typed and raw DBXStore exchange with CA-Clipper."""

import argparse
from functools import partial
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from abnahme import compare
from dbfndx import copy_files, original as run_original, port
from dos.dio_exports import exports
from dos.lauf import LOCAL, PORTABLE, ROOT


CREATE = ROOT / "fall217"
UPDATE = ROOT / "fall218"
CREATE_FILES = ("VALUES.DBX",)
UPDATE_FILES = (*CREATE_FILES, "PAGES.DBX")
INPUTS = {
    "INPUT.BIN": bytes(range(256)) * 32 + b"\x00\x1a\xff",
    "RLE.BIN": b"X" * 1001 + b"\x00" * 257 + b" " * 401 + b"\x1a",
    "CHANGE.BIN": b"NEW\x00" + bytes(range(255, -1, -1)) * 29 + b"\x1a",
}
OUTPUTS = {
    CREATE: {"OUTPUT.BIN": INPUTS["INPUT.BIN"], "RLEOUT.BIN": INPUTS["RLE.BIN"]},
    UPDATE: {"NEW.BIN": INPUTS["CHANGE.BIN"]},
}
original = partial(run_original, libraries=("DBXSTORE.LIB", "LLIBCE.LIB"))


def check(case, label, work):
    expected = case / "erwartet"
    compare(label + " trace", (work / "RESULT.TXT").read_bytes(), (expected / "RESULT.TXT").read_bytes())
    for name, payload in OUTPUTS[case].items():
        compare(label + " " + name, (work / name).read_bytes(), payload)
    structure = "ARR.BIN" if case == CREATE else "PAGES.DBX"
    compare(label + " " + structure, (work / structure).read_bytes(), (expected / structure).read_bytes())


def reader(case, inputs, files):
    with TemporaryDirectory(prefix="plypper-dbxstore-read-") as directory:
        work = Path(directory)
        copy_files(inputs, work, files)
        port(case, work, case / "erwartet")
        check(case, "Plypper reads DOS DBX", work)
        for name in files:
            compare(name + " unchanged on read", (work / name).read_bytes(), (inputs / name).read_bytes())


def write_inputs(directory, names):
    for name in names:
        (directory / name).write_bytes(INPUTS[name])


def check_create(library_dir, emulator, fresh, writer):
    input_names = ("INPUT.BIN", "RLE.BIN")
    write_inputs(writer, input_names)
    expected = CREATE / "erwartet"
    seed = original(library_dir, emulator, CREATE, inputs=writer, files=input_names) if fresh else expected
    if fresh:
        check(CREATE, "DOS creates DBX", seed)
    reader(CREATE, seed, CREATE_FILES)
    port(CREATE, writer, expected)
    check(CREATE, "Plypper creates DBX", writer)
    compare("New DBX file", (writer / "VALUES.DBX").read_bytes(), (seed / "VALUES.DBX").read_bytes())
    if fresh:
        readback = original(library_dir, emulator, CREATE, inputs=writer, files=CREATE_FILES)
        check(CREATE, "DOS reads Plypper DBX", readback)
    print("Fall 217 bestanden.", flush=True)
    return seed


def check_update(library_dir, emulator, fresh, seed, writer, work):
    expected = UPDATE / "erwartet"
    copy_files(seed, work, CREATE_FILES)
    write_inputs(work, ("CHANGE.BIN",))
    inputs = (*CREATE_FILES, "CHANGE.BIN")
    updated = original(library_dir, emulator, UPDATE, inputs=work, files=inputs) if fresh else expected
    if fresh:
        check(UPDATE, "DOS updates DBX", updated)
    reader(UPDATE, updated, UPDATE_FILES)
    port(UPDATE, work, expected)
    check(UPDATE, "Plypper updates DOS DBX", work)
    if fresh:
        readback = original(library_dir, emulator, UPDATE, inputs=work, files=UPDATE_FILES)
        check(UPDATE, "DOS reads updates made by Plypper", readback)
        write_inputs(writer, ("CHANGE.BIN",))
        dos_on_host = original(library_dir, emulator, UPDATE, inputs=writer, files=inputs)
        check(UPDATE, "DOS updates Plypper DBX", dos_on_host)
        reader(UPDATE, dos_on_host, UPDATE_FILES)
    print("Fall 218 bestanden.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dos", action="store_true", help="repeat the original DOS comparisons")
    parser.add_argument("--emulator", type=Path, default=os.environ.get("DOSBOX_X", PORTABLE))
    args = parser.parse_args()
    library_dir = Path(os.environ.get("DBXSTORE_ROOT", LOCAL / "dbxstore")) / "LIB"
    if args.dos:
        compare("DBXSTORE exports", exports(library_dir / "DBXSTORE.LIB"),
                (CREATE / "erwartet" / "EXPORTS.TXT").read_text().splitlines())
    with TemporaryDirectory(prefix="plypper-dbxstore-") as directory:
        root = Path(directory)
        writer, work = root / "writer", root / "work"
        writer.mkdir()
        work.mkdir()
        seed = check_create(library_dir, args.emulator, args.dos, writer)
        check_update(library_dir, args.emulator, args.dos, seed, writer, work)


if __name__ == "__main__":
    main()
