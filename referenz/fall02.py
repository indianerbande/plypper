#!/usr/bin/env python3
"""Create and read Clipper DBF/NTX files with DOS and plypper in both directions."""

import argparse
from hashlib import sha256
import os
from pathlib import Path
import shutil

from abnahme import compare, plypper
from dos.lauf import PORTABLE, copy_sources, diagnostics, require_dos_pass, run_directory, run_dos


PROJECT = Path(__file__).resolve().parents[1]
CASE = PROJECT / "referenz" / "dos" / "fall02"
INPUTS = ("MAKE.PRG", "READ.PRG", "MAKE.LNK", "READ.LNK", "RUN.BAT", "CHECK.BAT")
DATA = ("ITEMS.DBF", "ITEMS.NTX")


def plypper_read(work, bytecode):
    process = plypper(work, "run", bytecode)
    compare(f"{work.name} Runtime-Diagnosen", process.stderr, b"")
    compare(f"{work.name} Programmstatus", process.returncode, 0)


def exchange_files(source, destination):
    for name in DATA:
        shutil.copyfile(source / name, destination / name)


def hashes(work):
    return {name: sha256((work / name).read_bytes()).hexdigest() for name in DATA}


def create_and_read(work, original):
    for name, log in (("MAKE", "MAKEC.LOG"), ("READ", "READC.LOG")):
        process = plypper(work, "compile", "-w", "-o", f"{name}.ply", CASE / f"{name}.PRG")
        (work / log).write_bytes(process.stderr)
        compare(f"{name} Compilerdiagnosen", process.stderr, b"".join(diagnostics(original / log)))
        compare(f"{name} Compilerstatus", process.returncode, 0)
    create = plypper(work, "run", "MAKE.ply")
    compare("plypper beim Anlegen der Dateien", create.stderr, b"")
    compare("plypper Programmstatus beim Anlegen", create.returncode, 0)
    plypper_read(work, work / "READ.ply")
    compare("plypper liest plypper", (work / "RESULT.TXT").read_bytes(), (original / "RESULT.TXT").read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emulator", default=os.environ.get("DOSBOX_X", PORTABLE), type=Path)
    args = parser.parse_args()
    work = run_directory("fall02")
    dos = work / "dos"
    retro = work / "plypper"
    dos_reads_retro = work / "dos-liest-plypper"
    retro_reads_dos = work / "plypper-liest-dos"
    for directory in (dos, retro, dos_reads_retro, retro_reads_dos):
        directory.mkdir()
    print(f"Ausgaben und DBF/NTX-Dateien in {work}", flush=True)

    copy_sources(CASE, dos, INPUTS)
    run_dos(dos, args.emulator)
    require_dos_pass(dos)
    result = (dos / "RESULT.TXT").read_bytes()
    compare("DOS-Ausgabe gegen aufgezeichnete Referenz", result, (CASE / "erwartet/RESULT.TXT").read_bytes())
    print(f"DOS liest DOS: {len(result)} Byte Referenzausgabe", flush=True)

    create_and_read(retro, dos)
    print("plypper liest plypper: Ausgabe bytegleich", flush=True)

    exchange_files(retro, dos_reads_retro)
    shutil.copyfile(dos / "READ.EXE", dos_reads_retro / "READ.EXE")
    copy_sources(CASE, dos_reads_retro, ("CHECK.BAT",))
    run_dos(dos_reads_retro, args.emulator, batch="CHECK.BAT")
    require_dos_pass(dos_reads_retro)
    compare("DOS liest plypper", (dos_reads_retro / "RESULT.TXT").read_bytes(), result)
    compare("DBF/NTX nach Lesen durch DOS", hashes(dos_reads_retro), hashes(retro))
    print("DOS liest plypper: Ausgabe bytegleich", flush=True)

    exchange_files(dos, retro_reads_dos)
    plypper_read(retro_reads_dos, retro / "READ.ply")
    compare("plypper liest DOS", (retro_reads_dos / "RESULT.TXT").read_bytes(), result)
    compare("DBF/NTX nach Lesen durch plypper", hashes(retro_reads_dos), hashes(dos))
    print("plypper liest DOS: Ausgabe bytegleich")

    if hashes(dos)["ITEMS.NTX"] == hashes(retro)["ITEMS.NTX"]:
        size = (dos / "ITEMS.NTX").stat().st_size
        print(f"ITEMS.NTX: {size} Byte identisch")


if __name__ == "__main__":
    main()
