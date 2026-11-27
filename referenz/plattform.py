#!/usr/bin/env python3
"""Verify the portable reference cases from the recorded Clipper results."""

from pathlib import Path
import platform
from tempfile import TemporaryDirectory

from abnahme import check_reference, compare, plypper
from dos.lauf import diagnostics
from fall02 import create_and_read, exchange_files, hashes, plypper_read
from programm import SOURCES, check_program
from tastenlauf import keyboard_cases, replay_plypper


REFERENCES = Path(__file__).resolve().parent / "dos"


def check_database(work, original):
    create = work / "erzeugen"
    create.mkdir()
    create_and_read(create, original)
    compare("Erzeugter NTX-Index", (create / "ITEMS.NTX").read_bytes(), (original / "ITEMS.NTX").read_bytes())

    read = work / "lesen"
    read.mkdir()
    exchange_files(original, read)
    plypper_read(read, create / "READ.ply")
    compare("Ausgabe für die DOS-Dateien", (read / "RESULT.TXT").read_bytes(), (original / "RESULT.TXT").read_bytes())
    compare("Gelesene DOS-Dateien", hashes(read), hashes(original))
    print("Fall 02 bestanden. Ausgabe, NTX und Lesen des DOS-Dateipaars geprüft.", flush=True)


def check_keyboard(work, case, stem, data):
    work.mkdir()
    bytecode = work / f"{stem}.ply"
    build = plypper(work, "compile", "-w", "-o", bytecode, case / f"{stem}.PRG")
    compiler_log = case / "erwartet" / "COMPILE.LOG"
    expected = b"".join(diagnostics(compiler_log)) if compiler_log.is_file() else b""
    compare(f"{case.name} Compilerdiagnosen", build.stderr, expected)
    compare(f"{case.name} Compilerstatus", build.returncode, 0)

    cases = list(keyboard_cases(case))
    for name, keys in cases:
        result = replay_plypper(work / name, bytecode, keys, data)
        compare(f"{case.name}/{name}", result, (case / "erwartet" / f"{name}.TXT").read_bytes())
    print(f"Fall {case.name[-2:]} bestanden. {len(cases)} Protokolle bytegleich.", flush=True)


def main():
    print(f"plypper auf {platform.system()} {platform.machine()}, Python {platform.python_version()}", flush=True)
    check_reference(REFERENCES / "fall01" / "erwartet")
    with TemporaryDirectory(prefix="plypper-plattform-") as directory:
        work = Path(directory)
        original = REFERENCES / "fall02" / "erwartet"
        data = {name: (original / name).read_bytes() for name in ("ITEMS.DBF", "ITEMS.NTX")}
        check_database(work, original)
        check_keyboard(work / "fall03", REFERENCES / "fall03", "MASK", {})
        check_keyboard(work / "fall04", REFERENCES / "fall04", "BROWSE", data)
        for name in SOURCES:
            case = REFERENCES / name
            check_program(work / name, case, case / "erwartet")
        check_keyboard(work / "fall19", REFERENCES / "fall19", "MASK", {})
        check_keyboard(work / "fall20", REFERENCES / "fall20", "MASK", {})
        check_keyboard(work / "fall22", REFERENCES / "fall22", "MASK", {})
        check_keyboard(work / "fall32", REFERENCES / "fall32", "MASK", {})


if __name__ == "__main__":
    main()
