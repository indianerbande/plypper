#!/usr/bin/env python3
"""Replay DBEdit column formatting with individual keys."""

from dos.lauf import ROOT
from tastenlauf import check_project_keyboard, key_bytes, project_keyboard_options


CASE = ROOT / "fall91"
STEPS = (("down", "right", "enter"), ("pagedown", "esc"))


def keys():
    for step in STEPS:
        yield from map(key_bytes, (*step, "enter"))


if __name__ == "__main__":
    check_project_keyboard(CASE, keys(), **project_keyboard_options(__doc__))
    print("Fall 91. Beide Folgen mit Einzeltasten stimmen bytegleich mit CA-Clipper überein.")
