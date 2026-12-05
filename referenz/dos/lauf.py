#!/usr/bin/env python3
"""Run the original DOS toolchain against fall01 in a fresh work directory."""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parent
LOCAL = ROOT / ".lokal"
PORTABLE = (
    LOCAL / "emulator/bin/x64/Release/dosbox-x.exe"
    if os.name == "nt"
    else LOCAL / "emulator/dosbox-x-sdl2/dosbox-x.app/Contents/MacOS/dosbox-x"
)
INPUTS = ("MAIN.PRG", "SUPPORT.PRG", "INVALID.PRG", "REFER.CH", "MAIN.LNK", "RUN.BAT")


def run_directory(case):
    runs = LOCAL / "laeufe"
    runs.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=f"{case}-", dir=runs))


def copy_sources(source, work, names):
    for name in names:
        contents = (source / name).read_bytes()
        (work / name).write_bytes(b"\r\n".join(contents.splitlines()) + b"\r\n")


def run_dos(work, emulator, batch="RUN.BAT", timeout=90, *, drive_c=None, read_only=False,
            floppy=None, fat_image=None, environment=None, extra_args=(), log_name="dosbox.log"):
    emulator = emulator.expanduser().resolve()
    if not emulator.is_file():
        raise SystemExit(f"DOSBox-X fehlt: {emulator}")
    c_mount = f'mount c "{drive_c or LOCAL / "c"}"'
    if drive_c is None or read_only:
        c_mount += " -ro"
    floppy_mount = ["-c", f'mount a "{floppy}" -t floppy'] if floppy is not None else []
    if fat_image is not None:
        floppy_mount = [] if fat_image.is_file() else ["-c", f'imgmake "{fat_image}" -t fd_1440']
        floppy_mount += ["-c", f'imgmount a "{fat_image}" -t floppy']
    with (work / log_name).open("wb") as log:
        subprocess.run(
            [
                str(emulator),
                "-conf", str(ROOT / "dosbox-x.conf"),
                "-silent",
                *extra_args,
                "-c", c_mount,
                "-c", f'mount d "{work}"',
                *floppy_mount,
                "-c", "d:",
                "-c", f"call {batch}",
                "-c", "exit",
            ],
            cwd=LOCAL, env=environment, stdout=log, stderr=subprocess.STDOUT, timeout=timeout, check=True,
        )


def require_dos_pass(work):
    status = work / "STATUS.TXT"
    if not status.is_file() or status.read_bytes().splitlines()[-1:] != [b"PASS"]:
        raise SystemExit(f"DOS-Referenzlauf fehlgeschlagen. Protokolle in {work}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emulator", default=os.environ.get("DOSBOX_X", PORTABLE), type=Path)
    args = parser.parse_args()

    emulator = args.emulator.expanduser().resolve()
    if not emulator.is_file():
        parser.exit(1, f"DOSBox-X fehlt: {emulator}\n")
    drive_c = LOCAL / "c"
    for required in ("CLIP53/BIN/CLIPPER.EXE", "CLIP53/BIN/BLINKER.EXE", "CATOOLS/LIB/CT.LIB"):
        if not (drive_c / required).is_file():
            parser.exit(1, f"DOS-Installation unvollständig: {drive_c / required}\n")

    work = run_directory("fall01")
    copy_sources(ROOT / "fall01", work, INPUTS)
    print(f"Ausgaben und Build-Artefakte: {work}", flush=True)
    run_dos(work, emulator)

    status_path = work / "STATUS.TXT"
    status = status_path.read_text(encoding="cp437") if status_path.is_file() else ""
    print(status, end="")
    if not status.splitlines() or status.splitlines()[-1] != "PASS":
        parser.exit(1, "DOS-Referenzlauf fehlgeschlagen. Siehe Protokolle im Laufordner.\n")
    link = (work / "LINK.LOG").read_bytes()
    symbols = (work / "MAIN.MAP").read_bytes().split()
    if b"BLINKER : link was successful" not in link or b"CHARONLY" not in symbols:
        parser.exit(1, f"Linkerprotokoll oder CHARONLY-Symbol fehlt in {work}\n")

    expected_dir = ROOT / "fall01" / "erwartet"
    if (work / "RESULT.TXT").read_bytes() != (expected_dir / "RESULT.TXT").read_bytes():
        parser.exit(1, f"Abweichung von der Referenz in {work / 'RESULT.TXT'}\n")
    for name in ("MAIN.LOG", "SUPPORT.LOG", "INVALID.LOG"):
        actual = diagnostics(work / name)
        expected = diagnostics(expected_dir / name)
        if actual != expected:
            parser.exit(1, f"Abweichung von der Referenz in {work / name}\n")
    print("Blinker-Link und CHARONLY-Symbol bestätigt.")
    print("Programmausgabe und Compilerdiagnosen stimmen bytegenau überein.")


def diagnostics(path):
    return [
        line for line in path.read_bytes().splitlines(keepends=True)
        if b" Warning C" in line or b" Error C" in line
    ]


if __name__ == "__main__":
    main()
