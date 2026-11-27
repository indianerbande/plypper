#!/usr/bin/env python3
"""Run the GET WHEN and READ SAVE keyboard reference."""

from pathlib import Path

from tastenlauf import run_keyboard_case


if __name__ == "__main__":
    run_keyboard_case(Path(__file__).resolve().parent / "dos" / "fall19", "MASK")
