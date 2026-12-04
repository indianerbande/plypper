#!/usr/bin/env python3
"""Compare the ObjectDB catalog and transaction API with DOS recordings."""

import argparse
import json
import os
from pathlib import Path
from shutil import copyfile
from struct import Struct
from tempfile import TemporaryDirectory

from abnahme import compare, dos_status, plypper
from dos.dio_exports import exports
from dos.lauf import LOCAL, PORTABLE, ROOT, copy_sources, diagnostics, require_dos_pass, run_directory, run_dos
from programm import dbf_layout


CASE = ROOT / "objectdb"
VARIANTS = {"OBJECTDB": (), "ODBMSC8": ("CLASSY",)}
PROGRAMS = {
    "CHECK.PRG": ("version", ()),
    "TRANSACT.PRG": ("transactions", ("ITEMS.DBF", "SYSUSERS.DBF")),
    "DATA.PRG": ("data", ("ITEMS.DBF", "SYSUSERS.DBF")),
    "INDEX.PRG": ("index", ()),
    "RULE.PRG": ("rule", ()),
    "BINARY.PRG": ("binary", ()),
    "DDLMAIN.PRG": ("ddl", ()),
    "CTXDOS.PRG": ("context-dos", ()),
    "LOGDOS.PRG": ("log-dos", ()),
    "LOGIMAGE.PRG": ("log-image", ()),
    "LOGCHECK.PRG": ("log-check", ("ITEMS.DBF",)),
}
KEY_PROGRAM = "KEYFILES.PRG"
PROGRAMS[KEY_PROGRAM] = ("keyfiles", ("ITEMS.DBF", "SYSUSERS.DBF"))
PROGRAMS["VLF.PRG"] = ("vlf", ())
KEY_FILES = tuple(f"ITEMS.K{number:02}" for number in range(1, 8))
USER_KEYS = KEY_FILES[1:]
HEADER = Struct("<HHIIHHHHH")
KEY_EXPR_SIZE = 256
KEY_PREFIX = Struct("<II")
WORD = Struct("<H")
SCHEMA_PROGRAM = "DDLMAIN.PRG"
LOG_PROGRAMS = {"LOGDOS.PRG", "LOGIMAGE.PRG", "LOGCHECK.PRG"}
DOS_ONLY = {"CTXDOS.PRG", *LOG_PROGRAMS}


def reference(source):
    return CASE / "erwartet" / PROGRAMS[source][0]


def run_original(library_dir, name, source, emulator, inputs=()):
    work = run_directory("objectdb-" + name.lower())
    if source in LOG_PROGRAMS:
        (work / "LOG").mkdir()
    extra_libraries = VARIANTS[name]
    archive_libraries = (name, *extra_libraries, "LLIBCE", "CLD")
    for library in archive_libraries:
        filename = library + ".LIB"
        copyfile(library_dir / filename, work / filename)
    libraries = ",".join((name, *extra_libraries, "CLIPPER", "LLIBCE", "CLD"))
    objects = "CHECK.OBJ,SCHEMA.OBJ" if source == SCHEMA_PROGRAM else "CHECK.OBJ"
    (work / "PROGRAMM.LNK").write_bytes(
        f"FILE {objects}\r\nOUTPUT CHECK.EXE\r\nMAP S,A\r\nLIBRARY {libraries}\r\n".encode("ascii")
    )
    for path in inputs:
        copyfile(path, work / path.name)
    copy_sources(CASE, work, (source,))
    if source != "CHECK.PRG":
        (work / source).rename(work / "CHECK.PRG")
    copy_sources(ROOT, work, ("programm.bat",))
    if source == SCHEMA_PROGRAM:
        copy_sources(CASE, work, ("SCHEMA.PRG",))
        for header in ("OBJECTDB.CH", "ODBERR.CH", "DDL.CH"):
            copyfile(library_dir.parent / "INCLUDE" / header, work / header)
        batch = work / "programm.bat"
        command = b"BLINKER @PROGRAMM.LNK"
        batch.write_bytes(batch.read_bytes().replace(
            command, b"CLIPPER SCHEMA.PRG /N /W > SCHEMA.LOG\r\n"
                     b"IF ERRORLEVEL 1 GOTO COMPFAIL\r\n" + command,
        ))
    print(f"DOS-Lauf {work}", flush=True)
    run_dos(work, emulator, "PROGRAMM.BAT", timeout=30)
    require_dos_pass(work)
    return work


def table_contents(path):
    kind, count, header, size, fields, body = dbf_layout(path)
    # Some Clipper drivers omit the optional end-of-file marker.
    return kind, count, header, size, fields, body[:count * size]


def key_contents(path):
    data = path.read_bytes()
    signature, _, root, _, item_size, length, decimals, _, _ = HEADER.unpack_from(data)
    flags = HEADER.size + KEY_EXPR_SIZE
    expression = data[HEADER.size:flags].partition(b"\0")[0]
    count, = WORD.unpack_from(data, root)
    entries = []
    for slot in range(count + 1):
        offset, = WORD.unpack_from(data, root + WORD.size * (slot + 1))
        entry = root + offset
        child, recno = KEY_PREFIX.unpack_from(data, entry)
        if child:
            raise ValueError(f"{path}: key fixture must fit in one NTX page")
        if slot < count:
            entries.append((recno, data[entry + KEY_PREFIX.size:entry + item_size]))
    condition = data[flags + 4:flags + 4 + KEY_EXPR_SIZE].partition(b"\0")[0]
    return signature, length, decimals, expression, data[flags:flags + 3], condition, entries


def log_layout(work):
    folder = work / "LOG"
    kind, count, header, size, fields, _ = dbf_layout(folder / "OD000000.LOG")
    lines = [f"DBF {kind:02X} {count} {header} {size}"]
    for name, kind, layout in fields:
        width, decimals = layout
        lines.append(f"{name.decode('ascii')} {chr(kind)} {width} {decimals}")
    lines.append(f"ODB {(folder / 'OD000000.ODB').stat().st_size}")
    return "\n".join(lines) + "\n"


def compare_files(work, expected, source):
    compare(source + " output", (work / "RESULT.TXT").read_bytes(), (expected / "RESULT.TXT").read_bytes())
    for name in PROGRAMS[source][1]:
        compare(source + " " + name, table_contents(work / name), table_contents(expected / name))
    if source in LOG_PROGRAMS:
        compare("Native ObjectDB recovery files", log_layout(work), (expected / "LAYOUT.TXT").read_text())
    if source == "LOGIMAGE.PRG":
        compare_log_images(work / "LOG" / "OD000000.LOG", expected)
    if source == "LOGCHECK.PRG":
        compare_log_check(work / "LOG" / "OD000000.LOG", work, expected)
    if source == KEY_PROGRAM:
        for name in KEY_FILES:
            compare(source + " " + name, key_contents(work / name), key_contents(expected / name))


def compare_log_images(log, expected):
    run = plypper(ROOT.parent.parent, "objectdb-log", log)
    compare("DOS log reader status", run.returncode, 0)
    compare("DOS log reader diagnostics", run.stderr, b"")
    compare("Native ObjectDB images", json.loads(run.stdout), json.loads((expected / "IMAGES.JSON").read_text()))


def compare_log_check(log, directory, expected):
    run = plypper(directory, "objectdb-log", log, "--dbf-dir", directory)
    compare("DOS log checker status", run.returncode, 0)
    compare("DOS log checker diagnostics", run.stderr, b"")
    rows = json.loads(run.stdout)
    for row in rows:
        row["check"]["dbf"] = Path(row["check"]["dbf"]).name
    compare("Native ObjectDB log and DBF record chain", rows, json.loads((expected / "CHECK.JSON").read_text()))


def compare_log_restore(library_dir, archive, emulator):
    with TemporaryDirectory(prefix="plypper-native-undo-") as directory:
        root = Path(directory)
        marker = root / "RESTORE"
        marker.touch()
        original = run_original(library_dir, archive, "LOGCHECK.PRG", emulator, (marker,))
        files = ("ITEMS.DBF", "ITEMS.DBT", "ITEMS.K01", "ITEMS.K02")
        logs = ("LOG/OD000000.LOG", "LOG/OD000000.ODB")
        catalog = "SYSUSERS.DBF"
        original_user = table_contents(original / catalog)
        compare("DOS interrupted user catalog", original_user[-1][-9:], b"OD000000T")

        for source in ("LOGAPPLY.PRG", "LOGLOGIN.PRG"):
            work = root / Path(source).stem
            (work / "LOG").mkdir(parents=True)
            inputs = (*files, *logs)
            if source == "LOGLOGIN.PRG":
                inputs += (catalog,)
            for name in inputs:
                copyfile(original / name, work / name)

            bytecode = work / "apply.ply"
            build = plypper(work, "compile", "-w", "-o", bytecode, CASE / source)
            compare(source + " compiler status", build.returncode, 0)
            compare(source + " compiler diagnostics", build.stderr, b"")
            run = plypper(work, "run", bytecode, environment={"PLYPPER_LIBRARY_PROFILE": "objectdb"})
            compare(source + " runtime diagnostics", run.stderr, b"")
            compare(source + " program status", run.returncode, 7)
            if source == "LOGLOGIN.PRG":
                recovered_user = table_contents(work / catalog)
                compare("Recovered catalog structure", recovered_user[:-1], original_user[:-1])
                row_size = original_user[3]
                compare("Recovered DOS account", recovered_user[-1][-row_size:],
                        original_user[-1][-row_size:-1] + b"F")
            for name in logs:
                compare(name + " intact after " + source, (work / name).read_bytes(), (original / name).read_bytes())
            dos = run_original(library_dir, archive, "LOGREAD.PRG", emulator, (work / name for name in files))
            compare(source + " DBF, DBT and index read by DOS", (dos / "RESULT.TXT").read_bytes(),
                    b"GONE \r\nOLD  \r\nOTHER\r\nMEMO 810\r\nDELETED ADDED\r\n")


def check_port(source, expected, include_dir=None, emulator=None, original=None):
    with TemporaryDirectory(prefix="plypper-objectdb-") as directory:
        work = Path(directory)
        bytecode = work / "check.ply"
        arguments = [CASE / source]
        expected_diagnostics = diagnostics(expected / "COMPILE.LOG")
        if source == SCHEMA_PROGRAM:
            arguments = ["-I", include_dir, *arguments, CASE / "SCHEMA.PRG"]
            expected_diagnostics += diagnostics(expected / "SCHEMA.LOG")
        build = plypper(work, "compile", "-w", "-o", bytecode, *arguments)
        compare(source + " compiler status", build.returncode, 0)
        compare(source + " compiler diagnostics", build.stderr, b"".join(expected_diagnostics))
        run = plypper(work, "run", bytecode, environment={"PLYPPER_LIBRARY_PROFILE": "objectdb"})
        compare(source + " program status", run.returncode, dos_status(expected, "Program"))
        compare(source + " runtime diagnostics", run.stderr, b"")
        compare_files(work, expected, source)
        if source == KEY_PROGRAM:
            compare_key_readers(work, expected, include_dir.parent / "LIB", emulator)
        if source == "VLF.PRG" and original is not None:
            compare_memo_readers(work, original, expected, include_dir.parent / "LIB", emulator)


def compare_key_readers(work, expected, library_dir, emulator):
    files = ("ITEMS.DBF", *USER_KEYS)
    read = (expected / "READKEY.TXT").read_bytes()
    lines = read.splitlines(keepends=True)
    if len(lines) != 2 * len(USER_KEYS) + 1 or lines[-1] != b"ITEMS.K01 2 RECNO()\r\n":
        raise SystemExit("DOS could not traverse all original ObjectDB keys")
    user_orders = b"".join(lines[:-1])
    with TemporaryDirectory(prefix="plypper-objectdb-reader-") as directory:
        reader = Path(directory)
        bytecode = reader / "reader.ply"
        build = plypper(reader, "compile", "-w", "-o", bytecode, CASE / "READKEY.PRG")
        compare("Key reader compiler status", build.returncode, 0)
        compare("Key reader compiler diagnostics", build.stderr, b"")
        for label, inputs in (("original", expected), ("generated", work)):
            for name in files:
                copyfile(inputs / name, reader / name)
            run = plypper(reader, "run", bytecode)
            compare(label + " key reader status", run.returncode, 7)
            compare(label + " key reader diagnostics", run.stderr, b"")
            compare(label + " key traversal", (reader / "RESULT.TXT").read_bytes(), user_orders)
            (reader / "RESULT.TXT").unlink()
            if emulator is not None:
                dos = run_original(library_dir, "OBJECTDB", "READKEY.PRG", emulator, (inputs / name for name in (*files, KEY_FILES[0])))
                compare(label + " DOS key traversal", (dos / "RESULT.TXT").read_bytes(), read)


def compare_memo_readers(work, original, expected, library_dir, emulator):
    files = ("ITEMS.DBF", "ITEMS.DBT")
    source = "VLFREAD.PRG"
    memos = b"".join((expected / "RESULT.TXT").read_bytes().splitlines(keepends=True)[-2:])
    dos = run_original(library_dir, "OBJECTDB", source, emulator, (work / name for name in files))
    compare("DOS reads Plypper memo files", (dos / "RESULT.TXT").read_bytes(), memos)
    with TemporaryDirectory(prefix="plypper-objectdb-memo-reader-") as directory:
        reader = Path(directory)
        for name in files:
            copyfile(original / name, reader / name)
        bytecode = reader / "reader.ply"
        build = plypper(reader, "compile", "-w", "-o", bytecode, CASE / source)
        compare("Memo reader compiler status", build.returncode, 0)
        compare("Memo reader compiler diagnostics", build.stderr, b"")
        run = plypper(reader, "run", bytecode)
        compare("Memo reader program status", run.returncode, 7)
        compare("Memo reader diagnostics", run.stderr, b"")
        compare("Plypper reads DOS memo files", (reader / "RESULT.TXT").read_bytes(), memos)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dos", action="store_true", help="beide Varianten in DOSBox-X prüfen")
    parser.add_argument("--inventory", action="store_true", help="die lokal installierten Archivexporte prüfen")
    parser.add_argument("--emulator", type=Path, default=os.environ.get("DOSBOX_X", PORTABLE))
    args = parser.parse_args()
    library_dir = Path(os.environ.get("OBJECTDB_ROOT", LOCAL / "objectdb")) / "LIB"
    if args.dos or args.inventory:
        for name in VARIANTS:
            inventory = exports(library_dir / (name + ".LIB"))
            compare(name + " exports", inventory, (CASE / "erwartet" / (name + ".TXT")).read_text().splitlines())
            print(f"{name}.LIB, {len(inventory)} Exporte geprüft.")
    for source in PROGRAMS:
        expected = reference(source)
        if source == "LOGIMAGE.PRG":
            compare_log_images(expected / "OD000000.LOG", expected)
            if not args.dos:
                print(f"{source} bestanden.")
                continue
        if source == "LOGCHECK.PRG":
            compare_log_check(expected / "OD000000.LOG", expected, expected)
            if not args.dos:
                print(f"{source} bestanden.")
                continue
        if (source == SCHEMA_PROGRAM or source in DOS_ONLY) and not args.dos:
            continue
        original = None
        if args.dos:
            for name in (("ODBMSC8",) if source == "BINARY.PRG" else VARIANTS):
                original = run_original(library_dir, name, source, args.emulator)
                compare_files(original, expected, source)
                compare(name + " status", dos_status(original, "Program"), dos_status(expected, "Program"))
                for log in ("COMPILE.LOG", "SCHEMA.LOG") if source == SCHEMA_PROGRAM else ("COMPILE.LOG",):
                    compare(name + " " + log, diagnostics(original / log), diagnostics(expected / log))
        if source == "LOGCHECK.PRG" and args.dos:
            for name in VARIANTS:
                compare_log_restore(library_dir, name, args.emulator)
        if source in DOS_ONLY:
            result = "Originalfehler reproduziert." if source == "CTXDOS.PRG" else "Native Logdateien geprüft."
            print(f"{source} {result}")
        else:
            check_port(source, expected, library_dir.parent / "INCLUDE", args.emulator if args.dos else None, original)
            print(f"{source} bestanden.")


if __name__ == "__main__":
    main()
