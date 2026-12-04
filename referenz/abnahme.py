#!/usr/bin/env python3
"""Compare plypper's fall01 CLI behavior with a recorded DOS run."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from dos.lauf import diagnostics


ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "referenz" / "dos" / "fall01"


def plypper(work, *args, input_bytes=None, environment=None):
    command = [sys.executable, "-m", "plypper", *map(str, args)]
    return subprocess.run(
        command, cwd=work, env={**os.environ, "PYTHONPATH": str(ROOT), **(environment or {})},
        input=input_bytes, capture_output=True, timeout=30,
    )


def compare(label, actual, expected):
    if actual != expected:
        raise SystemExit(f"{label} weicht ab\nDOS      {expected!r}\nplypper {actual!r}")


def dos_status(work, prefix):
    status = (work / "STATUS.TXT").read_text(encoding="cp437")
    match = re.search(rf"^{re.escape(prefix)} ERRORLEVEL=([0-9]+)$", status, re.MULTILINE)
    if not match or not status.endswith("PASS\n"):
        raise SystemExit(f"Kein vollständiger DOS-Referenzlauf in {work}")
    return int(match[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dos-lauf", type=Path, default=CASE / "erwartet",
        help="Ordner eines frischen Original-Laufs oder der aufgezeichneten Referenz",
    )
    args = parser.parse_args()
    check_reference(args.dos_lauf)


def check_reference(dos):
    print(f"DOS-Referenz {dos.resolve()}", flush=True)

    with tempfile.TemporaryDirectory(prefix="plypper-fall01-") as directory:
        work = Path(directory)
        program = work / "main.ply"
        build = plypper(work, "compile", "-w", "-o", program, CASE / "MAIN.PRG", CASE / "SUPPORT.PRG")
        warnings = diagnostics(dos / "MAIN.LOG") + diagnostics(dos / "SUPPORT.LOG")
        compare("Compilerdiagnosen der gültigen Module", build.stderr, b"".join(warnings))
        compare("Compilerstatus der gültigen Module", build.returncode, 0)

        execution = plypper(work, "run", program)
        compare("Runtime-Diagnosen", execution.stderr, b"")
        compare("Programmstatus", execution.returncode, dos_status(dos, "Program"))
        compare("Programmausgabe RESULT.TXT", (work / "RESULT.TXT").read_bytes(), (dos / "RESULT.TXT").read_bytes())
        if (dos / "RUN.LOG").is_file():
            compare("Standardausgabe", execution.stdout, (dos / "RUN.LOG").read_bytes())

        invalid_program = work / "invalid.ply"
        invalid = plypper(work, "compile", "-w", "-o", invalid_program, CASE / "INVALID.PRG")
        compare("Compilerdiagnosen der ungültigen Quelle", invalid.stderr, b"".join(diagnostics(dos / "INVALID.LOG")))
        compare("Compilerstatus der ungültigen Quelle", invalid.returncode, dos_status(dos, "Invalid source"))
        compare("Bytecode für ungültige Quelle", invalid_program.exists(), False)

    print("Fall 01 bestanden")
    print(f"  RESULT.TXT bytegleich ({(dos / 'RESULT.TXT').stat().st_size} Bytes), Programmstatus {execution.returncode}")
    print(f"  Compilerdiagnosen bytegleich, Compilerstatus {build.returncode} / {invalid.returncode}")
    for line in (*warnings, *diagnostics(dos / "INVALID.LOG")):
        print(f"  {line.decode('cp437').rstrip()}")


if __name__ == "__main__":
    main()
