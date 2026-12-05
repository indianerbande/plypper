"""Shared keyboard replay and comparison for the DOS and plypper reference cases."""

import argparse
import json
import os
from pathlib import Path
import shutil
import struct
from tempfile import TemporaryDirectory

from abnahme import compare, dos_status, plypper
from dos.lauf import PORTABLE, copy_sources, diagnostics, require_dos_pass, run_directory, run_dos
from programm import run_original


KEYS = {
    "backspace": (0x0E08, b"\b"),
    "tab": (0x0F09, b"\t"),
    "enter": (0x1C0D, b"\r"),
    "esc": (0x011B, b"\x1b"),
    "left": (0x4B00, b"\x1b[D"),
    "right": (0x4D00, b"\x1b[C"),
    "up": (0x4800, b"\x1b[A"),
    "down": (0x5000, b"\x1b[B"),
    "home": (0x4700, b"\x1b[H"),
    "end": (0x4F00, b"\x1b[F"),
    "pageup": (0x4900, b"\x1b[5~"),
    "pagedown": (0x5100, b"\x1b[6~"),
    "ctrl-left": (0x7300, b"\x1b[1;5D"),
    "ctrl-right": (0x7400, b"\x1b[1;5C"),
    "ctrl-w": (0x1117, b"\x17"),
    "f1": (0x3B00, b"\x1bOP"),
    "alt-m": (0x3200, b"\x1b[109;3u"),
    "alt-o": (0x1800, b"\x1b[111;3u"),
    "alt-t": (0x1400, b"\x1b[116;3u"),
}


def key_bytes(key):
    if key in KEYS:
        return KEYS[key]
    if len(key) != 1 or not key.isascii() or not key.isprintable():
        raise ValueError(f"Unsupported reference key: {key}")
    return ord(key), key.encode("ascii")


def project_keyboard_options(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--dos", action="store_true", help="Tastenfolge in DOSBox-X erneut ausführen")
    parser.add_argument("--emulator", type=Path, default=PORTABLE)
    args = parser.parse_args()
    return {"dos": args.dos, "emulator": args.emulator, "first_key_ticks": 120}


def bios_injector(codes):
    if len(codes) > 15:
        raise ValueError("More keys than the DOS BIOS keyboard buffer can hold")
    # Each key uses MOV CX,key; MOV AH,05h; INT 16h (store keystroke).
    # The conditional branch skips the DOS error exit when AL is zero.
    store = bytes.fromhex("b4 05 cd 16 84 c0 74 05 b8 01 4c cd 21")
    return b"".join(b"\xb9" + struct.pack("<H", code) + store for code in codes) + bytes.fromhex("b8 00 4c cd 21")


def timer_program(codes, *, first_key_ticks=20, scan_codes=False):
    """Queue DOS test keys eight BIOS timer ticks apart after the startup delay."""
    code = bytearray()
    labels = {}
    words = []
    jumps = []

    def emit(hex_bytes):
        code.extend(bytes.fromhex(hex_bytes))

    def word(label):
        words.append((len(code), label))
        emit("00 00")

    def jump(opcode, label):
        emit(opcode)
        jumps.append((len(code), label))
        emit("00")

    emit("BA")                             # mov dx, handler
    word("handler")
    emit("B8 1C 25 CD 21 BA")              # DOS set interrupt vector 1Ch, then mov dx, paragraphs
    paragraphs = len(code)
    emit("00 00 B8 00 31 CD 21")            # DOS terminate and stay resident

    labels["handler"] = len(code)
    emit("50 53 51 52 56 1E 0E 1F FC")      # save registers, DS = CS, clear direction flag
    emit("FE 0E")                          # dec byte [ticks]
    word("ticks")
    jump("75", "done")                     # jnz done
    emit("C6 06")                          # mov byte [ticks], 8
    word("ticks")
    emit("02 8B 36" if scan_codes else "08 8B 36")                       # mov si, [next_key]
    word("next_key")
    emit("AD 85 C0")                       # lodsw, test ax, ax
    jump("74", "done")                     # jz done
    emit("89 36")                          # mov [next_key], si
    word("next_key")
    if scan_codes:
        # Put a make/break scan code in the emulated keyboard controller's output buffer.
        # The CT window driver reads IRQ1 before the BIOS typeahead buffer.
        emit("88 C4 B0 D2 E6 64 88 E0 E6 60")
    else:
        emit("89 C1 B4 05 CD 16")           # BIOS put keystroke CX into keyboard buffer
    labels["done"] = len(code)
    emit("1F 5E 5A 59 5B 58 CF")            # restore registers, iret

    labels["ticks"] = len(code)
    code.append(first_key_ticks)
    labels["next_key"] = len(code)
    word("sequence")
    labels["sequence"] = len(code)
    for key in (*codes, 0):
        code.extend(struct.pack("<H", key))

    for offset, label in words:
        struct.pack_into("<H", code, offset, 0x100 + labels[label])
    for offset, label in jumps:
        struct.pack_into("<b", code, offset, labels[label] - offset - 1)
    struct.pack_into("<H", code, paragraphs, (0x100 + len(code) + 15) // 16)
    return code


def replay_project_dos(case, compiled, emulator, keys, *, first_key_ticks=20):
    work = run_directory(f"{case.name}-live")
    shutil.copyfile(compiled / "CHECK.EXE", work / "CHECK.EXE")
    (work / "LIVE.TXT").touch()
    (work / "KEYS.COM").write_bytes(timer_program((code for code, _ in keys), first_key_ticks=first_key_ticks))
    # The timer handler lives only in this fresh DOSBox instance, which exits after the batch.
    (work / "LIVE.BAT").write_bytes(
        b"@ECHO OFF\r\nKEYS.COM\r\nCHECK.EXE\r\n"
        b"IF ERRORLEVEL 8 GOTO FAIL\r\nIF NOT ERRORLEVEL 7 GOTO FAIL\r\n"
        b"ECHO Program ERRORLEVEL=7> STATUS.TXT\r\nECHO PASS>> STATUS.TXT\r\nGOTO END\r\n"
        b":FAIL\r\nECHO FAIL>> STATUS.TXT\r\n:END\r\n"
    )
    run_dos(work, emulator, "LIVE.BAT", timeout=25)
    require_dos_pass(work)
    return work


def check_project_keyboard(case, keys, *, dos=False, emulator=PORTABLE, first_key_ticks=20):
    keys = tuple(keys)
    expected = (case / "erwartet" / "EINZEL.TXT").read_bytes()
    if dos:
        original = replay_project_dos(case, run_original(case, emulator), emulator, keys, first_key_ticks=first_key_ticks)
        compare("CA-Clipper Einzeltasten", (original / "RESULT.TXT").read_bytes(), expected)

    with TemporaryDirectory(prefix=f"plypper-{case.name}-live-") as directory:
        work = Path(directory)
        for name in ("plypper.project.json", "CHECK.PRG"):
            shutil.copyfile(case / name, work / name)
        (work / "LIVE.TXT").touch()
        build = plypper(work, "compile", "--project", "--diagnostics-format", "json")
        compare("Compilerstatus", build.returncode, 0)
        compare("Compilerdiagnosen", build.stderr.strip(), b"[]")
        run = plypper(work, "run", "--project", input_bytes=b"".join(sequence for _, sequence in keys))
        compare("Programmstatus", run.returncode, dos_status(case / "erwartet", "Program"))
        compare("Runtime-Diagnosen", run.stderr, b"")
        compare("CLI Einzeltasten", (work / "RESULT.TXT").read_bytes(), expected)


def build_dos(work, emulator, source, stem, harness=None):
    work.mkdir()
    copy_sources(source, work, (f"{stem}.PRG",))
    copy_sources(harness or source, work, (f"{stem}.LNK", "BUILD.BAT"))
    run_dos(work, emulator, batch="BUILD.BAT", timeout=20)
    require_dos_pass(work)
    return work / f"{stem}.EXE"


def prepare_data(work, data):
    work.mkdir()
    for name, contents in data.items():
        (work / name).write_bytes(contents)


def compare_data(work, data):
    for name, contents in data.items():
        compare(f"{work.name} Eingabedatei {name}", (work / name).read_bytes(), contents)


def replay_dos(work, emulator, source, executable, keys, data):
    prepare_data(work, data)
    copy_sources(source, work, ("RUN.BAT",))
    shutil.copyfile(executable, work / executable.name)
    (work / "KEYS.COM").write_bytes(bios_injector([code for code, _ in keys]))
    run_dos(work, emulator, timeout=15)
    require_dos_pass(work)
    compare_data(work, data)
    return (work / "RESULT.TXT").read_bytes()


def keyboard_cases(source):
    for name, keys in json.loads((source / "tasten.json").read_text(encoding="ascii")).items():
        yield name, [key_bytes(key) for key in keys]


def replay_plypper(work, bytecode, keys, data):
    prepare_data(work, data)
    result = plypper(work, "run", bytecode, input_bytes=b"".join(value for _, value in keys))
    compare(f"{work.name} plypper Runtime-Diagnosen", result.stderr, b"")
    compare(f"{work.name} plypper Programmstatus", result.returncode, 0)
    compare_data(work, data)
    return (work / "RESULT.TXT").read_bytes()


def run_keyboard_case(source, stem, inputs=(), *, harness=None):
    parser = argparse.ArgumentParser(description=f"{source.name} gegen DOS und plypper abspielen")
    parser.add_argument("--emulator", default=os.environ.get("DOSBOX_X", PORTABLE), type=Path)
    args = parser.parse_args()
    work = run_directory(source.name)
    print(f"Ausgaben und Protokolle in {work}", flush=True)

    data = {path.name: path.read_bytes() for path in inputs}
    dos = build_dos(work / "dos", args.emulator, source, stem, harness)
    native = work / "plypper"
    native.mkdir()
    bytecode = native / f"{stem}.ply"
    build = plypper(native, "compile", "-w", "-o", bytecode, source / f"{stem}.PRG")
    (native / "COMPILE.LOG").write_bytes(build.stderr)
    compare("Compilerdiagnosen", build.stderr, b"".join(diagnostics(dos.parent / "COMPILE.LOG")))
    compare("Compilerstatus", build.returncode, 0)

    for name, keys in keyboard_cases(source):
        original = replay_dos(dos.parent / name, args.emulator, harness or source, dos, keys, data)
        compare(f"{name} DOS gegen Aufzeichnung", original, (source / "erwartet" / f"{name}.TXT").read_bytes())

        actual = replay_plypper(native / name, bytecode, keys, data)
        compare(f"{name} Ergebnis und Bildschirmtext", actual, original)
        print(f"{name}: {len(original)} Bytes stimmen überein")
