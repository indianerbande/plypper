#!/usr/bin/env python3
"""Run the logical, date, and character mask keyboard reference."""

from pathlib import Path

from tastenlauf import run_keyboard_case


if __name__ == "__main__":
    root = Path(__file__).resolve().parent / "dos"
    run_keyboard_case(root / "fall20", "MASK", harness=root / "fall19")
