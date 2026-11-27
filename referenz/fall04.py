#!/usr/bin/env python3
"""Run the TBrowse keyboard reference with the original DBF/NTX pair."""

from pathlib import Path

from tastenlauf import run_keyboard_case


if __name__ == "__main__":
    dos = Path(__file__).resolve().parent / "dos"
    data = dos / "fall02" / "erwartet"
    run_keyboard_case(dos / "fall04", "BROWSE", (data / "ITEMS.DBF", data / "ITEMS.NTX"))
