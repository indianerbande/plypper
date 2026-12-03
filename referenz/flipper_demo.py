#!/usr/bin/env python3
"""Exercise the original CAD and Summer ’87 screen-driver demos via the host panel."""

import argparse
from base64 import b64decode
import json
import os
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def pointer(x, y, buttons):
    return {"pointer": {"x": x, "y": y, "buttons": buttons}}


def run_panel(cli, env, work, bytecode, events):
    result = subprocess.run([*cli, "run", "--text-panel", bytecode], cwd=work, env=env, check=True,
                            input="".join(json.dumps(e) + "\n" for e in events), capture_output=True,
                            text=True, timeout=30)
    frames = [json.loads(line) for line in result.stdout.splitlines()]
    if result.stderr or not frames or "graphics" in frames[-1] or not any(
            len(set(b64decode(f["graphics"]["pixels"]))) > 3 for f in frames if "graphics" in f):
        raise SystemExit(f"{bytecode} did not complete its graphics session and return to text")
    return frames


def check(original, work):
    for directory, name in (("EXAMPLES", "C_DEMO.PRG"), ("LIBRARY", "CAD_CLIP.PRG")):
        copyfile(original / directory / name, work / name)
    fonts = work / "FLIPPER" / "FONTS"
    fonts.mkdir(parents=True)
    for name in ("RMN8_15.@", "SIM1_32.#", "PAINT1.@", "FIX4_08.@", "FIX5_08.@"):
        copyfile(original / "FONTS" / name, fonts / name)
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    cli = [sys.executable, "-m", "plypper"]
    subprocess.run([*cli, "compile", "C_DEMO.PRG", "CAD_CLIP.PRG", "-o", "demo.ply"],
                   cwd=work, env=env, check=True, timeout=30)
    # Choose Draw and Box, set the two corners, then Drawing > Save.
    events = ["enter", "enter", "f2", "f8", pointer(240, 150, 1), pointer(240, 150, 0),
              pointer(330, 260, 1), pointer(330, 260, 0), pointer(40, 5, 0), pointer(40, 5, 1),
              pointer(40, 5, 0), pointer(40, 75, 1), "D", "R", "A", "W", "enter",
              pointer(40, 75, 0), pointer(490, 3, 1), "Y", "esc"]
    run_panel(cli, env, work, "demo.ply", events)
    sys.path.insert(0, str(ROOT))
    from plypper.flipper_cad_file import read_drawing
    _, layers = read_drawing((work / "DRAW.CAD").read_bytes())
    box, = layers[1].groups[0].shapes
    if len(layers) != 4 or box.kind != 1 or box.description != "Box type" or len(box.anchors()) != 2:
        raise SystemExit("C_DEMO did not save its box and layers")
    print("C_DEMO saved a drawing with four layers and a box, and returned to text mode.")

    for name in ("G_EXAM28.PRG", "TEST1.DBF"):
        copyfile(original / "EXAMPLES" / name, work / name)
    subprocess.run([*cli, "compile", "G_EXAM28.PRG", "-o", "driver.ply"], cwd=work, env=env, check=True)
    frames = run_panel(cli, env, work, "driver.ply", ["g", "g", "X", "enter", "enter", "esc"])
    if not any("Xhis is a get!!" in line for f in frames if "graphics" in f for line in f["lines"]):
        raise SystemExit("G_EXAM28 did not display the edited GET value")
    print("G_EXAM28 displayed the edited GET in graphics mode and returned to text mode.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, help="directory containing EXAMPLES, LIBRARY and FONTS")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="plypper-flipper-demo-") as directory:
        check(args.original.resolve(), Path(directory))
