#!/usr/bin/env python3
"""Compare the unmodified Class(y) 2.4b inheritance sample with plypper."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import sys
from zipfile import ZipFile

from abnahme import ROOT as PROJECT, compare, dos_status, plypper
from dos.lauf import LOCAL, PORTABLE, ROOT, copy_sources, diagnostics, require_dos_pass, run_directory, run_dos
from originalbeispiel import screen_reader
from programm import copy_classy_tools
from tastenlauf import bios_injector, key_bytes


CASE = ROOT / "fall82"
SOURCES = {
    "HERITEST.PRG": "a78ac576a09c3c7945d9d4287fa9678e0617bf076afd838911587f0b884e7894",
    "HTBOX.PRG": "2a6033d1a933959635dcb5de0cb805716cb57ad499f4c427d696c4ab66ee369c",
}
WIDTH, HEIGHT = 80, 25
SCENARIOS = {
    "esc": (("esc",), 3, ()),
    # The Down after Enter must be consumed by WAIT. Otherwise Esc leaves the next menu entry selected.
    "self-in-block": (("down",) * 6 + ("enter", "down", "esc"), 10, (b"self:top = 2",)),
    "scalar-classes": (("down",) * 7 + ("enter", "down", "esc"), 11,
                       (b"classH VALTYPE() className", b"6 B BLOCK", b"11 U NIL", b"12 N NUMERIC",
                        b"10 L LOGICAL", b"7 C CHARACTER", b"4 A ARRAY", b"8 D DATE")),
    "class-variables": (("down",) * 10 + ("enter", "down", "esc"), 14,
                        (b"Accessing :nRects and :nBoxes via the oBox object:", b"42 23",
                         b"Do the same use the Box() class function:", b"NIL")),
    "class-objects": (("down",) * 11 + ("enter", "down", "esc"), 15,
                      (b"Access class variables via a class object:",
                       b"Check that class object is same as returned by class function:", b".T.")),
}


def copy_original_sources(archive, work):
    with ZipFile(archive) as outer, ZipFile(BytesIO(outer.read("CSY24B.ZIP"))) as package:
        for name, digest in SOURCES.items():
            contents = package.read(f"SOURCE/SAMPLE/{name}")
            compare(f"SHA-256 von {name}", sha256(contents).hexdigest(), digest)
            (work / name).write_bytes(contents)


def run_original(work, emulator, keys, selected_row):
    copy_classy_tools(work)
    copy_sources(CASE, work, ("RUN.BAT", "HERITEST.LNK"))
    (work / "KEYS.COM").write_bytes(bios_injector([key_bytes(key)[0] for key in keys]))
    (work / "VGA.COM").write_bytes(screen_reader())
    run_dos(work, emulator, timeout=30)
    require_dos_pass(work)
    compare("Blinker-Link", b"BLINKER : link was successful" in (work / "LINK.LOG").read_bytes(), True)
    screen = (work / "VIDEO.BIN").read_bytes()
    compare("Größe der VGA-Aufzeichnung", len(screen), WIDTH * HEIGHT * 2)
    for label in (b"Private access", b"Self in block", b"Scalar classes", b"Class objects"):
        compare(f"DOS-Menüeintrag {label.decode('ascii')}", label in screen[::2], True)
    for row in sorted({3, 10, 11, selected_row}):
        start = (row * WIDTH + 6) * 2
        attributes = screen[start + 1:start + 36:2]
        compare(f"Auswahlfarbe in Menüzeile {row}", attributes, bytes([112 if row == selected_row else 61]) * 18)
    compare("DOS-Programmstatus", dos_status(work, "Program"), 0)
    return screen


def check_plypper(work, keys, original, wait_text):
    bytecode = work / "heritest.ply"
    build = plypper(work, "compile", "-w", "-o", bytecode, *(work / name for name in SOURCES))
    (work / "PLYBUILD.LOG").write_bytes(build.stderr)
    if build.returncode:
        diagnostic = build.stderr.decode("cp437").strip()
        raise SystemExit(f"Fall 82: Compilerstatus DOS 0, plypper {build.returncode}\n{diagnostic}")
    compare("Compilerdiagnosen", build.stderr, b"".join(diagnostics(work / "COMPILE.LOG")))
    from plypper.runtime import Runtime
    from plypper.terminal import Terminal

    terminal = Terminal()
    terminal.display = False
    waiting = None

    def replay():
        nonlocal waiting
        for index, key in enumerate(keys):
            if wait_text and index == len(keys) - 2:
                waiting = terminal.save(0, 0, HEIGHT - 1, WIDTH - 1).encode("cp437")
            yield from terminal.read_events((key,))

    terminal.key_reader = replay()
    status = Runtime(json.loads(bytecode.read_bytes()), terminal).run()
    compare("Programmstatus", status, dos_status(work, "Program"))
    if wait_text:
        compare("Bildschirm vor der WAIT-Tasteneingabe erfasst", waiting is not None, True)
        (work / "WAIT.BIN").write_bytes(waiting)
        text = b" ".join(waiting[::2].split())
        for expected in (*wait_text, b"Press any key to continue..."):
            compare(f"Ausgabe vor WAIT: {expected.decode('ascii')}", expected in text, True)
    actual = terminal.save(0, 0, HEIGHT - 1, WIDTH - 1).encode("cp437")
    (work / "PLYPPER.BIN").write_bytes(actual)
    for offset in range(0, len(original), 2):
        row, col = divmod(offset // 2, WIDTH)
        compare(f"VGA-Zelle ({row}, {col})", actual[offset:offset + 2], original[offset:offset + 2])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emulator", type=Path, default=os.environ.get("DOSBOX_X", PORTABLE))
    parser.add_argument("--archive", type=Path, default=LOCAL / "class24b.zip")
    parser.add_argument("--dos-only", action="store_true", help="nur das DOS-Original ausführen")
    args = parser.parse_args()
    if not args.archive.is_file():
        parser.error(f"Class(y)-Archiv fehlt: {args.archive}")
    sys.path.insert(0, str(PROJECT))
    work = run_directory(CASE.name)
    print(f"Referenzlauf {work}", flush=True)
    for scenario, (keys, selected_row, wait_text) in SCENARIOS.items():
        case_work = work / scenario
        case_work.mkdir()
        copy_original_sources(args.archive, case_work)
        original = run_original(case_work, args.emulator, keys, selected_row)
        if args.dos_only:
            print(f"{scenario}: CA-Clipper beendet das Programm mit Status 0.")
        else:
            check_plypper(case_work, keys, original, wait_text)
            print(f"{scenario}: {WIDTH * HEIGHT} VGA-Textzellen stimmen bytegleich überein. Programmstatus 0.")


if __name__ == "__main__":
    main()
