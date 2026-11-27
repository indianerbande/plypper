#!/usr/bin/env python3
"""Replay DBEdit navigation with individual keys in the CLI and DOSBox-X."""

import argparse
from pathlib import Path

from dos.lauf import PORTABLE, ROOT
from tastenlauf import check_project_keyboard, key_bytes


CASE = ROOT / "fall89"
STEPS = (
    ("down", "down", "right", "pagedown", "enter"),
    ("pagedown", "down", "esc"),
    ("right", "ctrl-right", "ctrl-right", "right", "enter"),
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
    print(f"Fall 89. {len(STEPS)} Folgen mit Einzeltasten stimmen bytegleich mit CA-Clipper überein.")


if __name__ == "__main__":
    main()
