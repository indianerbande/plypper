#!/usr/bin/env python3
"""Prepare the CA-Clipper 5.3 real-mode library from the Tools 3.0b update."""

import argparse
from hashlib import sha256
import os
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile

from lauf import LOCAL, PORTABLE, run_directory, run_dos


PATCH_SHA256 = "e8abd8a2bb7275450d6d82e4a6b2275bcbcfcca4d5d72f163f945e5100bd2031"
LIB_SHA256 = "9b2def042135529fb4d2d403c0e250179efae6136a0996c4d70b92c81fd62236"
PATCH_FILES = {"CHECK.EXE", "TOOLS30B.EXE"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="patch30b.zip aus The Oasis")
    parser.add_argument("--emulator", type=Path, default=os.environ.get("DOSBOX_X", PORTABLE))
    args = parser.parse_args()

    lib_dir = LOCAL / "c" / "CATOOLS" / "LIB"
    if not (lib_dir / "CT.LIB").is_file():
        parser.exit(1, f"Originalbibliothek fehlt unter {lib_dir}\n")
    if sha256(args.archive.read_bytes()).hexdigest() != PATCH_SHA256:
        parser.exit(1, "SHA-256 stimmt nicht mit patch30b.zip aus The Oasis überein.\n")

    work = run_directory("ct3-patch30b")
    drive = work / "c"
    base = drive / "CTBASE"
    target = drive / "CT53"
    floppy = work / "floppy"
    for folder in (base, target, floppy):
        folder.mkdir(parents=True)
    copyfile(lib_dir / "CT.LIB", base / "CT.LIB")
    with ZipFile(args.archive) as archive:
        for entry in archive.infolist():
            name = entry.filename.upper()
            if name in PATCH_FILES:
                (floppy / name).write_bytes(archive.read(entry))

    (work / "PATCH.BAT").write_bytes(
        b"@ECHO OFF\r\nA:\r\nCHECK C:\\CTBASE C:\\CT53 4 > D:\\PATCH.LOG\r\n"
    )
    run_dos(work, args.emulator, "PATCH.BAT", timeout=60, drive_c=drive, floppy=floppy)
    library = target / "CT.LIB"
    if not library.is_file() or sha256(library.read_bytes()).hexdigest() != LIB_SHA256:
        parser.exit(1, f"Patchlauf hat keine passende Bibliothek erzeugt. Protokolle unter {work}\n")

    installed = lib_dir / "CT53.LIB"
    if installed.exists() and sha256(installed.read_bytes()).hexdigest() != LIB_SHA256:
        parser.exit(1, f"Andere Bibliothek belegt den Zielpfad {installed}\n")
    if not installed.exists():
        copyfile(library, installed)
    print(f"Clipper Tools 3.0b für Clipper 5.3: {installed}")


if __name__ == "__main__":
    main()
