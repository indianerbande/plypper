#!/usr/bin/env python3
"""Replay Multi-Edit 7.00j's compiler and error navigation with HERITEST."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile

from abnahme import compare, plypper
from classy_beispiel import copy_original_sources
from dos.lauf import LOCAL, PORTABLE, ROOT, copy_sources, diagnostics, run_directory, run_dos
from programm import copy_classy_tools
from tastenlauf import bios_injector, key_bytes


CASE = ROOT / "multiedit"
PRG_DIR = r"D:\HERITEST"
ERROR_LINES = (32, 33)
ME_VERSION = b"V7.00jP"


def write_batch(path, commands):
    path.write_bytes(("\r\n".join(commands) + "\r\n").encode("ascii"))


def prepare_editor(work, archives, emulator):
    editor = work / "ME"
    editor.mkdir()
    for name in ("MEPROG.ZIP", "MEMISC.ZIP"):
        with ZipFile(archives / name) as package:
            package.extractall(editor)
    copy_sources(CASE, editor / "SRC", ("PROBE.S",))
    recompile = (editor / "UTILS/RECOMP.BAT").read_text(encoding="ascii").splitlines()
    commands = ["@ECHO OFF", r"CD \ME"]
    commands.extend(line + " >> CMAC.LOG" for line in recompile if line.startswith("CMAC.EXE "))
    commands.extend((r"CALL UTILS\MEMCL.BAT NOSPLIT", r"CMAC SRC\PROBE.S -PMAC > PROBE.LOG"))
    write_batch(work / "PREP.BAT", commands)
    run_dos(work, emulator, "PREP.BAT", timeout=120)
    for name in ("ME.MCL", "LANGUAGE.MAC", "PROBE.MAC"):
        compare(f"Multi-Edit-Komponente {name}", (editor / "MAC" / name).is_file(), True)
    compare("Version des Makrocompilers", ME_VERSION in (editor / "PROBE.LOG").read_bytes(), True)
    return editor


def prepare_project(work, archive, profile):
    project = work / "HERITEST"
    project.mkdir()
    copy_original_sources(archive, project)
    copy_classy_tools(project)
    headers = project / profile["build"]["includeDirectories"][0]
    headers.mkdir()
    for header in project.glob("*.CH"):
        header.rename(headers / header.name)
    copy_sources(ROOT / "fall82", project, ("HERITEST.LNK",))
    copyfile(CASE / "plypper.project.json", project / "plypper.project.json")

    build = profile["build"]
    commands = ["@ECHO OFF", "ECHO Working directory:", "CD"]
    switches = "/N /W" if build["warnings"] else "/N"
    for source in build["sources"]:
        commands.extend((f"CLIPPER {source} {switches}", "IF ERRORLEVEL 1 GOTO FAIL"))
    commands.extend((rf"{PRG_DIR}\BLINKER.EXE @HERITEST.LNK", "IF ERRORLEVEL 1 GOTO FAIL",
                     "ECHO PASS> BUILD.OK", "GOTO DONE", ":FAIL", "ECHO FAIL> BUILD.OK", ":DONE"))
    write_batch(project / "BUILD.BAT", commands)
    write_batch(project / "MAKE.BAT", ("@ECHO OFF", "CALL BUILD.BAT"))
    (project / "KEYS.COM").write_bytes(bios_injector([key_bytes("enter")[0]]))
    write_batch(work / "EDIT.BAT", (
        "@ECHO OFF", r"CD \HERITEST", "SET PATH=C:\\CLIP53\\BIN;D:\\ME;Z:\\",
        rf"SET INCLUDE={PRG_DIR}\{headers.name};C:\CLIP53\INCLUDE",
        rf"SET LIB=C:\CLIP53\LIB;{PRG_DIR}\BL6LIB", "SET CLIPPER=", "KEYS.COM",
        r"D:\ME\ME.EXE HERITEST.PRG /NR /LN /EMSOFF /RPROBE^PROBE",
    ))
    return project


def check_editor(work, emulator, project, editor, *, failing):
    (project / "OBSERVE.TXT").unlink(missing_ok=True)
    (project / "BUILD.OK").unlink(missing_ok=True)
    run_dos(work, emulator, "EDIT.BAT", timeout=35)
    log = editor / "MEERR.TMP"
    observed = (project / "OBSERVE.TXT").read_text(encoding="cp437").splitlines()
    compare("Beim Start geöffnete Quelle", observed[0], rf"BEGIN {PRG_DIR}\HERITEST.PRG")
    compare("Build-Arbeitsverzeichnis", log.read_bytes().splitlines()[:2],
            [b"Working directory:", PRG_DIR.encode("ascii")])
    compare("Build-Status", (project / "BUILD.OK").read_text().strip(), "FAIL" if failing else "PASS")
    compare("Blinker-Link", b"BLINKER : link was successful" in log.read_bytes(), not failing)
    prefix = "FAILED" if failing else "SUCCESS"
    copyfile(log, work / f"{prefix}.LOG")
    copyfile(project / "OBSERVE.TXT", work / f"{prefix}.TXT")
    if failing:
        compare("Erster und nächster Sprung", observed[1:], [
            rf"AFTER {PRG_DIR}\HTBOX.PRG:32:1", rf"NEXT {PRG_DIR}\HTBOX.PRG:33:1",
        ])
        reported = [line.decode("cp437").split()[0] for line in diagnostics(log)]
        compare("CA-Clipper-Fehlerorte", reported, [f"HTBOX.PRG({line})" for line in ERROR_LINES])


def check_plypper(project, profile, *, failing):
    manifest = project / "plypper.project.json"
    target = project / profile["build"]["output"]
    result = plypper(project.parent, "compile", "--project", manifest, "--diagnostics-format", "json")
    compare("Plypper-Compilerstatus", result.returncode, 2 if failing else 0)
    compare("Plypper-Standardausgabe beim Build", result.stdout, b"")
    (project.parent / ("PLY-FAIL.JSON" if failing else "PLY-PASS.JSON")).write_bytes(result.stderr)
    if failing:
        compare("Plypper-JSON-Diagnosen", json.loads(result.stderr.decode("utf-8")), [{
            "file": str((project / "HTBOX.PRG").resolve()), "line": 32, "column": None,
            "severity": "error", "code": "C2002", "message": "Incomplete statement or unbalanced delimiters",
        }])
    else:
        compare("Plypper-JSON-Diagnosen", json.loads(result.stderr.decode("utf-8")), [])
        result = plypper(project.parent, "run", "--project", manifest, input_bytes=key_bytes("esc")[1])
        compare("Plypper-Programmstatus bei Esc", result.returncode, 0)
        compare("Plypper-Runtime-Diagnosen", result.stderr, b"")
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emulator", type=Path, default=os.environ.get("DOSBOX_X", PORTABLE))
    parser.add_argument("--multiedit", type=Path, default=LOCAL / "multiedit")
    parser.add_argument("--classy-archive", type=Path, default=LOCAL / "class24b.zip")
    args = parser.parse_args()
    for archive in (args.classy_archive, args.multiedit / "MEPROG.ZIP", args.multiedit / "MEMISC.ZIP"):
        if not archive.is_file():
            parser.error(f"Originalarchiv fehlt: {archive}")
    work = run_directory("multiedit")
    print(f"Multi-Edit-Referenzlauf {work}", flush=True)
    profile = json.loads((CASE / "plypper.project.json").read_bytes())
    editor = prepare_editor(work, args.multiedit, args.emulator)
    project = prepare_project(work, args.classy_archive, profile)
    check_editor(work, args.emulator, project, editor, failing=False)
    target = check_plypper(project, profile, failing=False)
    executable = project / "HERITEST.EXE"
    artifacts = [executable, target]
    original_hashes = [sha256(path.read_bytes()).digest() for path in artifacts]

    source = project / "HTBOX.PRG"
    original = source.read_bytes()
    try:
        lines = original.split(b"\r\n")
        for line in ERROR_LINES:
            lines[line - 1] += b" )"
        source.write_bytes(b"\r\n".join(lines))
        check_editor(work, args.emulator, project, editor, failing=True)
        check_plypper(project, profile, failing=True)
        compare("Artefakte des erfolgreichen Builds bleiben nach Fehlern erhalten",
                [sha256(path.read_bytes()).digest() for path in artifacts], original_hashes)
    finally:
        source.write_bytes(original)
    print("Multi-Edit 7.00j: Build erfolgreich, Fehlersprünge zu HTBOX.PRG:32 und :33 bestätigt.")
    print("Plypper: Projektdatei für Build und Lauf geladen, JSON-Diagnose zu HTBOX.PRG:32 bestätigt.")


if __name__ == "__main__":
    main()
