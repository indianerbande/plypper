#!/usr/bin/env python3
"""Replay individual AChoice keys through the CLI and optionally through DOSBox-X."""

import argparse
from pathlib import Path

from dos.lauf import PORTABLE, ROOT
from tastenlauf import check_project_keyboard, key_bytes


CASE = ROOT / "fall87"
STEPS = (
    ("down", "down", "enter"),
    ("pagedown", "pagedown", "down", "enter"),
    ("end", "up", "esc"),
    ("ctrl-home", "ctrl-end", "ctrl-pageup", "ctrl-pagedown", "enter"),
)
CONTROL_KEYS = {
    "ctrl-home": (0x7700, b"\x1b[1;5H"), "ctrl-end": (0x7500, b"\x1b[1;5F"),
    "ctrl-pageup": (0x8400, b"\x1b[5;5~"), "ctrl-pagedown": (0x7600, b"\x1b[6;5~"),
}


def keys():
    for step in STEPS:
        for key in (*step, "enter"):
            yield CONTROL_KEYS[key] if key in CONTROL_KEYS else key_bytes(key)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dos", action="store_true", help="Tastenfolge in DOSBox-X erneut ausführen")
    parser.add_argument("--emulator", type=Path, default=PORTABLE)
    args = parser.parse_args()
    check_project_keyboard(CASE, keys(), dos=args.dos, emulator=args.emulator)
    print(f"Fall 87. {len(STEPS)} Folgen mit Einzeltasten stimmen bytegleich mit CA-Clipper überein.")


if __name__ == "__main__":
    main()
