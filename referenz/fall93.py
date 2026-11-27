#!/usr/bin/env python3
"""Replay a Clipper LISTBOX form with individual keys."""

import json
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from abnahme import compare, dos_status, plypper
from dos.lauf import ROOT
from tastenlauf import check_project_keyboard, key_bytes, project_keyboard_options


CASE = ROOT / "fall93"
KEYS = (
    "f1", "down", "f1", "down", "f1", "enter", "enter",
    "down", "esc", "enter",
    "down", "tab", "Z", "enter", "enter",
)


def check_text_panel():
    reference = CASE / "erwartet"
    with TemporaryDirectory(prefix="plypper-fall93-panel-") as directory:
        work = Path(directory)
        for name in ("plypper.project.json", "CHECK.PRG"):
            copyfile(CASE / name, work / name)
        (work / "LIVE.TXT").touch()
        build = plypper(work, "compile", "--project")
        compare("Textpanel Compilerstatus", build.returncode, 0)
        input_bytes = "".join(json.dumps(key) + "\n" for key in KEYS).encode("ascii")
        run = plypper(work, "run", "--project", "--text-panel", input_bytes=input_bytes)
        compare("Textpanel Programmstatus", run.returncode, dos_status(reference, "Program"))
        compare("Textpanel Runtime-Diagnosen", run.stderr, b"")
        compare("Textpanel Einzeltasten", (work / "RESULT.TXT").read_bytes(), (reference / "EINZEL.TXT").read_bytes())
        frames = [json.loads(line) for line in run.stdout.splitlines()]
        compare("Textpanel zeigt die fokussierte Liste ohne Cursor", any(
            frame["lines"][3][4] == "╔" and frame["cursor"] is None for frame in frames
        ), True)


if __name__ == "__main__":
    check_project_keyboard(CASE, map(key_bytes, KEYS), **project_keyboard_options(__doc__))
    check_text_panel()
    print("Fall 93. Drei Folgen mit Einzeltasten stimmen in der CLI und im Textpanel bytegleich mit CA-Clipper überein.")
