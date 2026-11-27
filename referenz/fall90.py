#!/usr/bin/env python3
"""Replay DBEdit user functions with individual keys in the CLI and DOSBox-X."""

import argparse
from pathlib import Path

from dos.lauf import PORTABLE, ROOT
from tastenlauf import check_project_keyboard, key_bytes


CASE = ROOT / "fall90"
FIRST_KEY_TICKS = 120  # Wait for the original program to create and fill its DBF before testing idle.
STEPS = (
    ("down", "right", "enter"),
    ("right", "right", "r", "down", "esc"),
    ("r", "enter"),
)


def keys():
    for step in STEPS:
        yield from (key_bytes(key) for key in (*step, "enter"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dos", action="store_true", help="Tastenfolge in DOSBox-X erneut ausführen")
    parser.add_argument("--emulator", type=Path, default=PORTABLE)
    args = parser.parse_args()
    check_project_keyboard(CASE, keys(), dos=args.dos, emulator=args.emulator, first_key_ticks=FIRST_KEY_TICKS)
    print(f"Fall 90. {len(STEPS)} Folgen mit Einzeltasten stimmen bytegleich mit CA-Clipper überein.")


if __name__ == "__main__":
    main()
