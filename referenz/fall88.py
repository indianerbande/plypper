#!/usr/bin/env python3
"""Replay AChoice callbacks with individual keys in the CLI and DOSBox-X."""

import argparse
from pathlib import Path

from dos.lauf import PORTABLE, ROOT
from tastenlauf import check_project_keyboard, key_bytes


CASE = ROOT / "fall88"
STEPS = (
    ("up", "down", "a", "a", "enter"),
    ("pagedown", "home", "esc"),
    ("r", "down", "enter"),
)


def keys():
    for step in STEPS:
        yield from (key_bytes(key) for key in (*step, "enter"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dos", action="store_true", help="Tastenfolge in DOSBox-X erneut ausführen")
    parser.add_argument("--emulator", type=Path, default=PORTABLE)
    args = parser.parse_args()
    check_project_keyboard(CASE, keys(), dos=args.dos, emulator=args.emulator)
    print(f"Fall 88. {len(STEPS)} Folgen mit Einzeltasten stimmen bytegleich mit CA-Clipper überein.")


if __name__ == "__main__":
    main()
