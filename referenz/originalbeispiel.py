#!/usr/bin/env python3
"""Run unmodified samples from the locally installed Clipper Tools 3."""

import argparse
from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
from shutil import copyfile
import struct
import sys
from unittest.mock import patch

from abnahme import ROOT as PROJECT, compare, dos_status, plypper
from dos.lauf import LOCAL, PORTABLE, ROOT, copy_sources, diagnostics, require_dos_pass, run_directory, run_dos
from tastenlauf import bios_injector, key_bytes


SAMPLES = LOCAL / "c/CATOOLS/CTSOURCE/SAMPLES"
DIGESTS = {
    "BIORTHM": "0829e0fccd1e668e34092e1585182a377e6f281068393bb3b7437278298593ed",
    "FILECNT": "ff68cee8365104ad92c2a784ab1e454be41d47bb1484b8a214e8358b138ebdb7",
    "FTOKEN": "41f082dfd53a19aa37b179266f1fa37d337b4c4e4783d7b8e7988567564a0ab3",
}
KEYS = {"BIORTHM": tuple("010180x"), "FILECNT": ()}
CHECKED_ROWS = 7
WIDTH = 80


def screen_reader():
    """8086 DOS program that writes page zero of VGA text memory to VIDEO.BIN."""
    invalid = bytes.fromhex("b8 01 4c cd 21")  # DOS exit status 1
    code = bytearray.fromhex(
        "0e 1f ba 00 00 31 c9 b4 3c cd 21 73 05"  # create VIDEO.BIN
    )
    code.extend(invalid)
    code.extend(bytes.fromhex(
        "89 c3 b8 00 b8 8e d8 31 d2 b9 a0 0f b4 40 cd 21 73 05"  # write 4,000 bytes at B800:0000
    ))
    code.extend(invalid)
    code.extend(bytes.fromhex("b4 3e cd 21 73 05"))  # close the saved screen
    code.extend(invalid)
    code.extend(bytes.fromhex("b8 00 4c cd 21"))
    struct.pack_into("<H", code, 3, 0x100 + len(code))
    return code + b"VIDEO.BIN\0"


def clock_reader():
    """8086 DOS program that records the date reported by interrupt 21h."""
    invalid = bytes.fromhex("b8 01 4c cd 21")
    code = bytearray.fromhex(
        "0e 1f b4 2a cd 21 89 0e 00 00 89 16 00 00"  # store year and packed month/day
        " ba 00 00 31 c9 b4 3c cd 21 73 05"  # create CLOCK.DAT
    )
    code.extend(invalid)
    write = len(code)
    code.extend(bytes.fromhex("89 c3 ba 00 00 b9 04 00 b4 40 cd 21 73 05"))
    code.extend(invalid)
    code.extend(bytes.fromhex("b4 3e cd 21 73 05"))
    code.extend(invalid)
    code.extend(bytes.fromhex("b8 00 4c cd 21"))
    data = 0x100 + len(code)
    for offset, address in ((8, data), (12, data + 2), (15, data + 4), (write + 3, data)):
        struct.pack_into("<H", code, offset, address)
    return code + b"\0\0\0\0CLOCK.DAT\0"


def observed_date(path):
    year, day, month = struct.unpack("<HBB", path.read_bytes())
    return date(year, month, day)


def run_original(work, sample, emulator):
    copyfile(SAMPLES / f"{sample}.PRG", work / f"{sample}.PRG")
    linker = (ROOT / "programm.lnk").read_text(encoding="ascii").replace("CHECK", sample)
    (work / f"{sample}.LNK").write_bytes(linker.replace("\n", "\r\n").encode("ascii"))
    action = (
        "@ECHO OFF", "SET PATH=C:\\CLIP53\\BIN;Z:\\", "SET INCLUDE=C:\\CLIP53\\INCLUDE",
        "SET LIB=C:\\CLIP53\\LIB;C:\\CATOOLS\\LIB", "SET CLIPPER=",
        f"CLIPPER {sample}.PRG /W > COMPILE.LOG", "IF ERRORLEVEL 1 GOTO FAIL",
        f"BLINKER @{sample}.LNK > LINK.LOG", "IF ERRORLEVEL 1 GOTO FAIL",
        "CLOCK.COM", "IF ERRORLEVEL 1 GOTO FAIL", "COPY CLOCK.DAT START.DAT > NUL",
        "KEYS.COM", "IF ERRORLEVEL 1 GOTO FAIL",
        "CD DATA", "CLS", f"D:\\{sample}.EXE", "IF ERRORLEVEL 1 GOTO FAIL",
        "CD \\", "VGA.COM", "IF ERRORLEVEL 1 GOTO FAIL",
        "CLOCK.COM", "IF ERRORLEVEL 1 GOTO FAIL",
        "IF NOT EXIST VIDEO.BIN GOTO FAIL", "ECHO PASS> STATUS.TXT", "GOTO END",
        ":FAIL", "ECHO FAIL> STATUS.TXT", ":END", "",
    )
    (work / "RUN.BAT").write_bytes("\r\n".join(action).encode("ascii"))
    (work / "KEYS.COM").write_bytes(bios_injector([key_bytes(key)[0] for key in KEYS[sample]]))
    (work / "VGA.COM").write_bytes(screen_reader())
    (work / "CLOCK.COM").write_bytes(clock_reader())
    for _ in range(2):
        (work / "START.DAT").unlink(missing_ok=True)
        (work / "STATUS.TXT").unlink(missing_ok=True)
        run_dos(work, emulator, timeout=25)
        require_dos_pass(work)
        start = observed_date(work / "START.DAT")
        if start == observed_date(work / "CLOCK.DAT"):
            return (work / "VIDEO.BIN").read_bytes()[:CHECKED_ROWS * WIDTH * 2], start
    raise SystemExit("Das DOS-Datum wechselte während beider Vergleichsläufe.")


def run_plypper(work, sample, system_date):
    sys.path.insert(0, str(PROJECT))
    from plypper.dates import ClipperDate
    from plypper.runtime import Runtime
    from plypper.terminal import Terminal

    target = work / f"{sample}.ply"
    build = plypper(work, "compile", "-w", "-o", target, work / f"{sample}.PRG")
    compare("Compilerstatus", build.returncode, 0)
    (work / "RETRO.LOG").write_bytes(build.stderr)
    terminal = Terminal()
    terminal.display = False
    terminal.key_reader = terminal.read_events(KEYS[sample])
    previous = Path.cwd()
    try:
        os.chdir(work / "DATA")
        with patch("plypper.runtime.today", return_value=ClipperDate.from_date(system_date)):
            result = Runtime(json.loads(target.read_bytes()), terminal).run()
    finally:
        os.chdir(previous)
    compare("Programmstatus", result, 0)
    return terminal.save(0, 0, CHECKED_ROWS - 1, WIDTH - 1).encode("cp437"), build.stderr


def run_ftoken(work, source, emulator):
    copy_sources(ROOT / "beispiele/ftoken", work, ("CHECK.PRG", "PROGRAMM.LNK", "RUN.BAT"))
    copyfile(source, work / source.name)
    run_dos(work, emulator, timeout=35)
    require_dos_pass(work)
    native = work / "plypper"
    native.mkdir()
    bytecode = native / "check.ply"
    build = plypper(native, "compile", "-w", "-o", bytecode, work / "CHECK.PRG", work / source.name)
    compare("Compilerstatus", build.returncode, 0)
    expected = diagnostics(work / "COMPILE.LOG") + diagnostics(work / "SUPPORT.LOG")
    compare("Compilerdiagnosen", build.stderr, b"".join(expected))
    execution = plypper(native, "run", bytecode)
    compare("Runtime-Diagnosen", execution.stderr, b"")
    compare("Programmstatus", execution.returncode, dos_status(work, "Program"))
    compare("Token-Protokoll", (native / "RESULT.TXT").read_bytes(), (work / "RESULT.TXT").read_bytes())
    print("FTOKEN.PRG bestanden. 2.002 Tokens einschließlich des Übergangs an der Puffergrenze.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emulator", default=os.environ.get("DOSBOX_X", PORTABLE), type=Path)
    parser.add_argument("--sample", choices=tuple(DIGESTS), action="append")
    args = parser.parse_args()
    for sample in args.sample or DIGESTS:
        source = SAMPLES / f"{sample}.PRG"
        if not source.is_file():
            parser.exit(1, f"Die lokale Originalquelle fehlt: {source}\n")
        compare("SHA-256 der Originalquelle", sha256(source.read_bytes()).hexdigest(), DIGESTS[sample])
        work = run_directory(sample.lower())
        if sample == "FTOKEN":
            print(f"Referenzlauf {work}", flush=True)
            run_ftoken(work, source, args.emulator)
            continue
        data = work / "DATA"
        data.mkdir()
        if sample == "FILECNT":
            for name in ("ONE.PRG", "TWO.PRG", "TABLE.DBF", "README"):
                (data / name).touch()
            (data / "FOLDER").mkdir()
        print(f"Referenzlauf {work}", flush=True)
        original, system_date = run_original(work, sample, args.emulator)
        actual, warnings = run_plypper(work, sample, system_date)
        (work / "RETRO.BIN").write_bytes(actual)
        compare("Compilerdiagnosen", warnings, b"".join(diagnostics(work / "COMPILE.LOG")))
        if actual != original:
            for index, (expected, seen) in enumerate(zip(original, actual)):
                if expected != seen:
                    row, col = divmod(index // 2, WIDTH)
                    raise SystemExit(f"{sample} weicht in VGA-Zelle ({row}, {col}) ab. Siehe VIDEO.BIN und RETRO.BIN.")
            compare("Länge der VGA-Aufzeichnung", len(actual), len(original))
        print(f"{sample}.PRG bestanden. {CHECKED_ROWS * WIDTH} Zeichen und Attribute stimmen überein.")


if __name__ == "__main__":
    main()
