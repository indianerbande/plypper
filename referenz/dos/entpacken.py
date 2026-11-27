#!/usr/bin/env python3
"""Prepare a local DOS installation from separately supplied original media."""

import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parent
LOCAL = ROOT / ".lokal"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clipper-media", required=True, type=Path,
                        help="Verzeichnis mit DISK5 und DISK6 der Clipper-5.3-Installationsmedien")
    parser.add_argument("--tools-image", type=Path, help="Pfad zum lokalen Clipper-Tools-3-Diskettenabbild")
    parser.add_argument("--deark", default="deark", help="Pfad zum Deark-Programm")
    parser.add_argument("--clipper-only", action="store_true", help="Nur Compiler, Linker, Bibliotheken und Header entpacken")
    args = parser.parse_args()
    if not args.clipper_only and (args.tools_image is None or not args.tools_image.is_file()):
        parser.error("Ein vorhandenes Tools-Diskettenabbild mit --tools-image angeben.")
    disk5 = args.clipper_media / "DISK5"
    disk6 = args.clipper_media / "DISK6"
    for path in (disk5 / "CLIPPER.EX_", disk5 / "BLINKER.EX_", disk5 / "CL.BA_", disk6 / "CLIPPER.LI_"):
        if not path.is_file():
            parser.error(f"Clipper-Installationsdatei fehlt: {path}")

    deark = shutil.which(args.deark)
    if not deark:
        parser.exit(1, f"Deark fehlt: {args.deark}\n")

    files = {
        "BIN": {
            "CLIPPER.EXE": disk5 / "CLIPPER.EX_",
            "BLINKER.EXE": disk5 / "BLINKER.EX_",
            "CL.BAT": disk5 / "CL.BA_",
        },
        "LIB": {p.stem + ".LIB": p for p in disk6.glob("*.LI_")},
        "INCLUDE": {p.stem + ".CH": p for p in disk5.glob("*.C_")},
    }
    for folder, members in files.items():
        destination = LOCAL / "c" / "CLIP53" / folder
        destination.mkdir(parents=True, exist_ok=True)
        for name, compressed in sorted(members.items()):
            with tempfile.TemporaryDirectory() as temporary:
                process = subprocess.run(
                    [deark, "-m", "cazip", "-d", "-od", temporary, str(compressed)],
                    capture_output=True, text=True, check=True,
                )
                reported = re.search(r"crc \(reported\): (0x[\da-f]+)", process.stdout)
                calculated = re.search(r"crc \(calculated\): (0x[\da-f]+)", process.stdout)
                if not reported or not calculated or int(reported[1], 16) != int(calculated[1], 16):
                    parser.exit(1, f"CAZIP-Prüfsumme fehlt oder weicht ab: {compressed}\n")
                decoded, = Path(temporary).iterdir()
                shutil.copyfile(decoded, destination / name)
        print(f"{folder}: {len(members)} Dateien entpackt und CRC geprüft")

    if args.clipper_only:
        return
    working_copy = LOCAL / "install" / "TOOLS3.IMG"
    working_copy.parent.mkdir(parents=True, exist_ok=True)
    if not working_copy.exists():
        shutil.copyfile(args.tools_image, working_copy)
    print(f"Tools-Diskettenkopie: {working_copy}")


if __name__ == "__main__":
    main()
