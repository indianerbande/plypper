#!/usr/bin/env python3
"""Compare field and standalone BLOB exchange with CA-Clipper."""

import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from abnahme import compare
from dbfndx import copy_files, original, port
from dos.dio_exports import exports
from dos.lauf import LOCAL, PORTABLE, ROOT


PAYLOAD = b"HEADER" + bytes(range(256)) * 272 + b"END"
SHORT = bytes(range(255, -1, -1)) + b"\x00\x1a"
INPUTS = {"INPUT.BIN": PAYLOAD, "SHORT.BIN": SHORT, "ZERO.BIN": b""}
MEMO_LIBRARIES = ("DBFMEMO.LIB", "LLIBCE.LIB")
BLOB_LIBRARIES = ("DBFBLOB.LIB", *MEMO_LIBRARIES)
CASES = (
    ("fall215", ("ITEMS.DBF", "ITEMS.FPT", "BYCODE.NTX"), MEMO_LIBRARIES,
     {"OUTPUT.BIN": PAYLOAD, "COPY.BIN": SHORT, "APPEND.BIN": PAYLOAD[:-1] + SHORT, "EMPTY.BIN": b""}),
    ("fall216", ("RAW.DBV",), BLOB_LIBRARIES,
     {"OUTPUT.BIN": PAYLOAD, "SLICE.BIN": PAYLOAD[64999:65015]}),
)


def check_case(library_dir, emulator, fresh, specification):
    name, files, libraries, outputs = specification
    case = ROOT / name
    expected = case / "erwartet"

    def check(label, work):
        compare(label + " trace", (work / "RESULT.TXT").read_bytes(), (expected / "RESULT.TXT").read_bytes())
        for output, contents in outputs.items():
            compare(label + " " + output, (work / output).read_bytes(), contents)

    with TemporaryDirectory(prefix=f"plypper-{name}-") as directory:
        root = Path(directory)
        reader, writer = root / "reader", root / "writer"
        reader.mkdir()
        writer.mkdir()
        for filename, contents in INPUTS.items():
            (writer / filename).write_bytes(contents)
        if fresh:
            seed = original(library_dir, emulator, case, libraries=libraries, files=INPUTS, inputs=writer)
            check("DOS imports and exports", seed)
        else:
            seed = expected

        copy_files(seed, reader, files)
        port(case, reader, expected)
        check("Plypper exports DOS data", reader)
        for filename in files:
            compare(filename + " unchanged on read", (reader / filename).read_bytes(), (seed / filename).read_bytes())

        port(case, writer, expected)
        check("Plypper imports and exports", writer)
        if fresh:
            readback = original(library_dir, emulator, case, libraries=libraries, files=files, inputs=writer)
            check("DOS exports Plypper data", readback)
    print(f"Fall {name.removeprefix('fall')} bestanden.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dos", action="store_true", help="repeat the original DOS comparisons")
    parser.add_argument("--emulator", type=Path, default=os.environ.get("DOSBOX_X", PORTABLE))
    args = parser.parse_args()
    library_dir = Path(os.environ.get("DBFBLOB_ROOT", LOCAL / "dbfblob")) / "LIB"
    if args.dos:
        compare("DBFBLOB exports", exports(library_dir / "DBFBLOB.LIB"),
                (ROOT / "fall215" / "erwartet" / "EXPORTS.TXT").read_text().splitlines())
    for specification in CASES:
        check_case(library_dir, args.emulator, args.dos, specification)


if __name__ == "__main__":
    main()
