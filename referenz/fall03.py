#!/usr/bin/env python3
"""Run the GET/READ keyboard reference."""

from pathlib import Path

from tastenlauf import run_keyboard_case


if __name__ == "__main__":
    run_keyboard_case(Path(__file__).resolve().parent / "dos" / "fall03", "MASK")
