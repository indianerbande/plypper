#!/usr/bin/env python3
"""Run the GET binding reference for DBF, arrays and memory variables."""

from pathlib import Path

from tastenlauf import run_keyboard_case


if __name__ == "__main__":
    root = Path(__file__).resolve().parent / "dos"
    run_keyboard_case(root / "fall22", "MASK", harness=root / "fall19")
