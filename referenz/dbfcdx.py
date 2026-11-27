#!/usr/bin/env python3
"""Verify the DBFCDX sample on the original Clipper 5.3 driver."""

import argparse
import os
from pathlib import Path

from programm import PORTABLE, ROOT, compare, dbf_layout, run_original
from dos.lauf import diagnostics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emulator", type=Path, default=os.environ.get("DOSBOX_X", PORTABLE))
    args = parser.parse_args()
    case = ROOT / "dbfcdx"
    expected = case / "erwartet"
    result = run_original(case, args.emulator)
    compare("DBFCDX compiler diagnostics", list(diagnostics(result / "COMPILE.LOG")),
            list(diagnostics(expected / "COMPILE.LOG")))
    compare("DBFCDX program output", (result / "RESULT.TXT").read_bytes(),
            (expected / "RESULT.TXT").read_bytes())
    compare("DBFCDX table layout and records", dbf_layout(result / "ITEMS.DBF"),
            dbf_layout(expected / "ITEMS.DBF"))
    for filename in ("ITEMS.CDX", "ITEMS.FPT"):
        compare(filename, (result / filename).read_bytes(), (expected / filename).read_bytes())
    print("DBFCDX: 13 Ergebniszeilen, DBF-Feldlayout und Datensätze, CDX und FPT stimmen überein.")


if __name__ == "__main__":
    main()
