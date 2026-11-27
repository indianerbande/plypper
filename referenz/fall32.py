#!/usr/bin/env python3
"""Run the decimal GET keyboard reference."""

from pathlib import Path

from tastenlauf import run_keyboard_case


if __name__ == "__main__":
    root = Path(__file__).resolve().parent / "dos"
    run_keyboard_case(root / "fall32", "MASK", harness=root / "fall19")
