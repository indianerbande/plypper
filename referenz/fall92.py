#!/usr/bin/env python3
"""Replay MemoEdit with individual keys."""

from dos.lauf import ROOT
from tastenlauf import check_project_keyboard, key_bytes, project_keyboard_options


CASE = ROOT / "fall92"
STEPS = (
    ("end", "!", "ctrl-w"),
    ("X", "esc"),
    ("down", "down", "X", "esc"),
    ("alt-m", "f1", "X", "f1", "ctrl-w"),
)


def keys():
    for step in STEPS:
        yield from map(key_bytes, (*step, "enter"))


if __name__ == "__main__":
    check_project_keyboard(CASE, keys(), **project_keyboard_options(__doc__))
    print("Fall 92. Alle vier Folgen mit Einzeltasten stimmen bytegleich mit CA-Clipper überein.")
