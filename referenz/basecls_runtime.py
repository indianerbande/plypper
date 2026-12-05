#!/usr/bin/env python3
"""Compare BASECLS pointer input and two-session DBF access with CA-Clipper."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
from shlex import split
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory

from abnahme import compare, dos_status, plypper
from dos.lauf import LOCAL, PORTABLE, ROOT, copy_sources, diagnostics, require_dos_pass, run_directory, run_dos
from programm import dbf_layout


PROJECT = ROOT.parent.parent
CASES = {"mouse": ROOT / "fall207", "shared": ROOT / "fall208"}
# Position in percent of the display, SDL button number (zero for movement), and pressed state.
POINTER_STEPS = (
    (75, 25, 0, 0), (75, 25, 1, 1), (25, 50, 0, 0), (25, 50, 1, 0),
    (25, 50, 3, 1), (25, 50, 3, 0), (25, 50, 2, 1), (25, 50, 2, 0),
    (25, 50, 1, 1), (25, 50, 1, 0), (25, 50, 3, 1), (25, 50, 3, 0),
    (25, 50, 1, 1), (25, 50, 1, 0), (25, 50, 3, 1), (25, 50, 3, 0),
)
PROFILE = {"PLYPPER_LIBRARY_PROFILE": "basecls"}
ROLES = ("OWNER", "PEER")
SHARED_FILES = tuple(role + ".TXT" for role in ROLES)
HOST_RUN = """\
from pathlib import Path
import sys
from plypper.runner import run_program
raise SystemExit(run_program(Path(sys.argv[1]), "80x25", False, arguments=sys.argv[2:]))
"""


def build_port(case, work, expected):
    program = work / "check.ply"
    result = plypper(work, "compile", "-w", "-o", program, case / "CHECK.PRG")
    compare(case.name + " compiler status", result.returncode, 0)
    compare(case.name + " compiler diagnostics", result.stderr, b"".join(diagnostics(expected / "COMPILE.LOG")))
    return program


def prepare_dos(case, library_dir):
    work = run_directory(case.name)
    print(f"DOS-Lauf {work}", flush=True)
    for name in ("BASECLS.LIB", "SUPERCLS.LIB", "CT.LIB", "LLIBCE.LIB"):
        copyfile(library_dir / name, work / name)
    copy_sources(case, work, ("CHECK.PRG", "programm.lnk"))
    copy_sources(ROOT, work, ("programm.bat",))
    return work


def phase_files(work):
    for name in ("MOUSE.GO", "MOUSE.OK"):
        (work / name).write_bytes(b" 0")


def mouse_dos(case, library_dir, emulator):
    work = prepare_dos(case, library_dir)
    phase_files(work)
    if sys.platform == "darwin":
        shim, load_option, link_args = work / "replay.dylib", "DYLD_INSERT_LIBRARIES", ["-dynamiclib"]
    elif sys.platform.startswith("linux"):
        shim, load_option, link_args = work / "replay.so", "LD_PRELOAD", ["-shared", "-fPIC", "-ldl"]
    else:
        raise SystemExit("The fresh mouse comparison uses an SDL2 build on macOS or Linux.")
    try:
        headers = split(subprocess.check_output(["sdl2-config", "--cflags"], text=True))
        subprocess.run(["cc", *headers, str(case / "replay_sdl.c"), "-o", str(shim), "-pthread", *link_args],
                       check=True, timeout=15)
    except FileNotFoundError as error:
        raise SystemExit("The fresh mouse comparison requires cc and sdl2-config.") from error
    steps = work / "steps.txt"
    steps.write_text("".join(f"{x} {y} {button} {down}\n" for x, y, button, down in POINTER_STEPS))
    environment = {
        **os.environ, load_option: str(shim), "SDL_VIDEODRIVER": "dummy",
        "DOS_POINTER_GO": str(work / "MOUSE.GO"), "DOS_POINTER_ACK": str(work / "MOUSE.OK"),
        "DOS_POINTER_STEPS": str(steps),
    }
    run_dos(work, emulator, "PROGRAMM.BAT", timeout=30, environment=environment,
            extra_args=("-set", "sdl middle_unlock=none", "-set", "keyboard auxdevice=3button"))
    require_dos_pass(work)
    return work


def mouse_port(case, work, expected):
    sys.path.insert(0, str(PROJECT))
    from plypper.runtime import Runtime
    from plypper.terminal import GraphicsPointer, Terminal

    class ReplayTerminal(Terminal):
        phase = 0
        buttons = 0

        def poll_text_pointer(self):
            if self.phase >= len(POINTER_STEPS) or self.text_pointer_handler is None:
                return
            phase = f"{self.phase + 1:2d}".encode("ascii")
            if (work / "MOUSE.GO").read_bytes() != phase:
                return
            x, y, button, down = POINTER_STEPS[self.phase]
            if button:
                mask = {1: 1, 2: 4, 3: 2}[button]
                if down:
                    self.buttons |= mask
                else:
                    self.buttons &= ~mask
            col = (self.column_count - 1) * x // 100
            row = (self.row_count - 1) * y // 100
            self.text_pointer_handler(GraphicsPointer(col * 8, row * 8, self.buttons))
            self.phase += 1
            (work / "MOUSE.OK").write_bytes(phase)

    phase_files(work)
    path = build_port(case, work, expected)
    program = json.loads(path.read_bytes())
    program["library_profile"] = "basecls"
    previous = Path.cwd()
    try:
        os.chdir(work)
        result = Runtime(program, ReplayTerminal(), program_path=path).run()
    finally:
        os.chdir(previous)
    compare(case.name + " program status", result, dos_status(expected, "Program"))


def shared_signals(work):
    for role in ROLES:
        (work / (role + ".FLG")).write_bytes(b"0")


def shared_dos(case, library_dir, emulator):
    work = prepare_dos(case, library_dir)
    run_dos(work, emulator, "PROGRAMM.BAT", timeout=30)
    require_dos_pass(work)
    shared_signals(work)

    def run_role(role):
        (work / (role + ".BAT")).write_bytes(
            (f"@ECHO OFF\r\nCHECK.EXE {role} > {role}.ERR\r\n"
             f"IF ERRORLEVEL 8 GOTO FAIL\r\n"
             f"IF NOT ERRORLEVEL 7 GOTO FAIL\r\n"
             f"ECHO PASS> {role}.STA\r\nGOTO END\r\n"
             f":FAIL\r\nECHO FAIL> {role}.STA\r\n:END\r\n").encode("ascii")
        )
        run_dos(work, emulator, role + ".BAT", timeout=22, log_name=role + ".log")
        compare(role + " DOS status", (work / (role + ".STA")).read_bytes(), b"PASS\r\n")
        compare(role + " DOS diagnostics", (work / (role + ".ERR")).read_bytes(), b"")

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(run_role, ROLES))
    return work


def shared_port(case, work, expected):
    program = build_port(case, work, expected)

    def run_role(role=None):
        args = [] if role is None else [role]
        result = subprocess.run([sys.executable, "-c", HOST_RUN, str(program), *args], cwd=work,
                                env={**os.environ, "PYTHONPATH": str(PROJECT), **PROFILE},
                                capture_output=True, timeout=22)
        compare((role or "SETUP") + " program status", result.returncode, 7)
        compare((role or "SETUP") + " runtime diagnostics", result.stderr, b"")

    run_role()
    shared_signals(work)
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(run_role, ROLES))


def shared_dbf(work):
    kind, count, header, size, fields, body = dbf_layout(work / "ITEMS.DBF")
    return kind, count, header, size, fields, body[:count * size]


def check_files(name, work, expected):
    for filename in ("RESULT.TXT",) if name == "mouse" else SHARED_FILES:
        compare(filename, (work / filename).read_bytes(), (expected / filename).read_bytes())
    if name == "shared":
        compare("ITEMS.DBF", shared_dbf(work), shared_dbf(expected))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dos", action="store_true", help="repeat the reference runs with DOSBox-X")
    parser.add_argument("--emulator", type=Path, default=os.environ.get("DOSBOX_X", PORTABLE))
    parser.add_argument("case", metavar="{mouse,shared}", nargs="*")
    args = parser.parse_args()
    if unknown := set(args.case) - CASES.keys():
        parser.error("unknown case: " + ", ".join(sorted(unknown)))
    library_dir = Path(os.environ.get("BASECLS_ROOT", LOCAL / "basecls")) / "LIB"
    for name in args.case or CASES:
        case = CASES[name]
        expected = case / "erwartet"
        dos, port = (mouse_dos, mouse_port) if name == "mouse" else (shared_dos, shared_port)
        if args.dos:
            original = dos(case, library_dir, args.emulator)
            check_files(name, original, expected)
        with TemporaryDirectory(prefix="plypper-" + case.name + "-") as directory:
            work = Path(directory)
            port(case, work, expected)
            check_files(name, work, expected)
        print(f"{case.name} bestanden.", flush=True)


if __name__ == "__main__":
    main()
