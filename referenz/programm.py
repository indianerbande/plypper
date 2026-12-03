#!/usr/bin/env python3
"""Compare a Clipper program with the recorded or freshly generated DOS result."""

import argparse
import json
import os
from pathlib import Path
from shutil import copyfile
import struct
from tempfile import TemporaryDirectory

from abnahme import compare, dos_status, plypper
from dos.lauf import LOCAL, PORTABLE, ROOT, copy_sources, diagnostics, require_dos_pass, run_directory, run_dos


SOURCES = {
    "fall05": ("CORE.CH",), "fall06": (), "fall07": (), "fall08": (),
    "fall09": (), "fall10": (), "fall11": (), "fall12": (), "fall13": (), "fall14": (), "fall15": (),
    "fall16": (), "fall17": (), "fall18": (), "fall21": (), "fall23": (), "fall24": (), "fall25": (),
    "fall26": (), "fall27": (), "fall28": (), "fall29": (), "fall30": (), "fall31": (), "fall33": (),
    "fall34": (), "fall35": (), "fall36": (), "fall37": (), "fall38": (), "fall39": (),
    "fall40": (), "fall41": (), "fall42": (), "fall43": (), "fall44": (), "fall45": (), "fall46": (), "fall47": (), "fall48": (), "fall49": (), "fall50": (), "fall51": (), "fall52": (), "fall53": (), "fall54": (), "fall55": (), "fall56": (), "fall57": (), "fall58": (), "fall59": (), "fall60": ("COUNTER.PRG", "BOOSTED.PRG"), "fall61": ("STOCK.PRG", "SPECIAL.PRG"),
    "fall62": ("ROOT.PRG", "LEFT.PRG", "RIGHT.PRG", "DIAMOND.PRG"),
    "fall63": ("STOCK.PRG", "SPECIAL.PRG"), "fall64": (), "fall65": ("STOCK.PRG", "SPECIAL.PRG"),
    "fall66": (), "fall67": (), "fall68": (), "fall69": (),
    "fall70": (), "fall71": (), "fall72": (), "fall73": (), "fall74": (), "fall75": (), "fall76": (), "fall77": (),
    "fall78": (), "fall79": (), "fall80": (), "fall81": (), "fall83": (),
    "fall84": ("BASE.PRG", "CHILD.PRG"), "fall85": ("BASE.PRG", "CHILD.PRG", "EMPTY.PRG"), "fall86": (), "fall87": (), "fall88": (), "fall89": (), "fall90": (),
    "fall91": (), "fall92": (), "fall93": (), "fall94": (), "fall95": (), "fall96": (),
    "fall97": (), "fall98": (), "fall99": (), "fall100": (),
    "fall101": (), "fall102": (), "fall103": (),
    "fall104": (), "fall105": (), "fall106": ("FORMAT.FMT",), "fall107": (), "fall108": (), "fall109": (),
    "fall110": (), "fall111": (), "fall112": (), "fall113": (), "fall114": (),
    "fall115": ("PARBOX.PRG", "KIDBOX.PRG"), "fall116": (), "fall117": (), "fall118": (), "fall119": ("BOTH.PRG",),
    "fall120": (), "fall121": (), "fall122": ("QBOTH.PRG",), "fall123": (), "fall124": (), "fall125": (),
    "fall126": (), "fall127": (), "fall128": (), "fall129": (), "fall130": (),
    "fall131": (), "fall132": (), "fall133": (), "fall134": (), "fall135": (),
}
TEXT_PANEL_CASES = {"fall125", "fall126", "fall127", "fall128", "fall129", "fall131", "fall133", "fall134", "fall135"}
TABLES = {
    "fall07": ("STOCK.DBF", "FLAGS.DBF"), "fall08": ("ITEMS.DBF",), "fall09": ("ITEMS.DBF",),
    "fall10": ("DATES.DBF",), "fall11": ("NOTES.DBF",), "fall13": ("PEOPLE.DBF",),
    "fall23": ("DATA.DBF",),
    "fall29": ("DATA.DBF",), "fall33": ("PEOPLE.DBF",), "fall34": ("DATA.DBF",), "fall37": ("DATA.DBF",),
    "fall39": ("DATA.DBF",), "fall89": ("ARTIKEL.DBF", "LEER.DBF"), "fall90": ("STOCK.DBF", "EMPTY.DBF"),
    "fall91": ("STOCK.DBF",),
    "fall95": ("SOURCE.DBF", "CLONE.DBF", "CHOSEN.DBF", "BASIC.DBF", "EXTRA.DBF"),
    "fall97": ("SOURCE.DBF", "TARGET.DBF", "FULL.DBF", "PICK.DBF", "NEXTS.DBF", "STOPS.DBF", "SINGLE.DBF",
               "VISIBLE.DBF", "HIDDEN.DBF", "START.DBF", "TAIL.DBF"),
    "fall98": ("INPUT.DBF", "FILE.DBF", "BACK.DBF", "DEST.DBF", "WRONG.DBF", "OTHER.DBF"),
    "fall100": ("LAYOUT.DBF", "SORTED.DBF", "SCOPED.DBF", "INBACK.DBF"),
    "fall104": ("MAIN.DBF", "TOTALS.DBF", "JOINED.DBF"), "fall106": ("NOTES.DBF",), "fall111": ("T.DBF",),
}
INPUT_FILES = {
    "fall112": ("TEST.FRM", "TEST.LBL"), "fall127": ("TESTFONT.@",),
    "fall131": ("FROMDOS.CAD", "FROMHOST.CAD"),
}
OUTPUT_FILES = {
    "fall100": ("FIXED.TXT", "PLAIN.TXT", "QUOTED.TXT"),
    "fall101": ("BLOCK.TXT", "TYPED.TXT", "PRINTED.PRN"),
    "fall102": ("DISPA.TXT", "DISPB.TXT", "LISTA.TXT", "LISTB.TXT"),
    "fall106": ("NUMBERS.TXT",), "fall112": ("REPORT.TXT", "LABELS.TXT"), "fall126": ("SAMPLE.PIC",),
    "fall135": ("FOUR.PIC",),
}
MEM_FILES = {"fall105": ("ALLVARS.MEM", "EXCEPT.MEM", "LIKEVAR.MEM", "NOVARS.MEM", "SELECTED.MEM")}
FPT_HEADERS = {"fall106": ("NOTES.FPT",)}
EXCHANGES = {
    "fall09": ("ITEMS.DBF", "ITEMS.NTX"),
    "fall11": ("NOTES.DBF", "NOTES.DBT"),
    "fall13": ("PEOPLE.DBF", "CODES.NTX", "GROUPS.NTX"),
    "fall23": ("DATA.DBF", "BYNUM.NTX", "BYDATE.NTX"),
    "fall33": ("PEOPLE.DBF", "BYCITY.NTX", "BYSEQ.NTX", "BYDATE.NTX"),
    "fall37": ("DATA.DBF", "UNIQ.NTX"),
    "fall39": ("DATA.DBF", "BYCODE.NTX", "BYQTY.NTX", "BYUNIQ.NTX"),
    "fall66": ("ITEMS.DBF", "ITEMS.CDX", "ITEMS.FPT"),
    "fall67": ("ITEMS.DBF", "ITEMS.CDX"),
    "fall68": ("STOCK.DBF", "STOCK.CDX", "LOOKUP.CDX"),
    "fall69": ("STOCK.DBF", "STOCK.CDX"),
    "fall98": ("FOX.DBF", "FOX.FPT", "FOX.CDX", "BACK.DBF", "BACK.DBT", "DEST.DBF", "DEST.DBT"),
}
WRITABLE_EXCHANGES = {"fall33", "fall39"}


def dbf_layout(path):
    data = path.read_bytes()
    count, header, record = struct.unpack_from("<IHH", data, 4)
    fields = []
    for offset in range(32, header, 32):
        if data[offset] == 13:
            break
        name = data[offset:offset + 11].split(b"\0", 1)[0]
        fields.append((name, data[offset + 11], data[offset + 16:offset + 18]))
    return data[0], count, header, record, fields, data[header:]


def mem_variables(path):
    data = path.read_bytes()
    variables = []
    position = 0
    while position < len(data) and data[position] != 0x1a:
        header = data[position:position + 32]
        name = header[:11].split(b"\0", 1)[0]
        kind = chr(header[11] & 0x7f)
        size = int.from_bytes(header[16:18], "little") if kind == "C" else 1 if kind == "L" else 8
        start = position + 32
        position = start + size
        variables.append((name, kind, header[17] if kind == "N" else None, data[start:position]))
    if data[position:] != b"\x1a":
        raise ValueError(f"Invalid MEM end marker in {path}")
    return sorted(variables)


def copy_classy_tools(work):
    classy = Path(os.environ.get("CLASSY_ROOT", LOCAL / "classy-2.4b"))
    blinker = Path(os.environ.get("BLINKER6_ROOT", LOCAL / "blinker6"))
    headers = classy / "INCLUDE"
    files = (
        classy / "OBJ/_CYCLASS.OBJ", classy / "LIB/CLASSY.LIB",
        blinker / "Bin/BLINKER.EXE", blinker / "Bin/BLINKER.DLL",
    )
    link_library = blinker / "Lib/BLXCLP53.LIB"
    if not (headers / "CLASS(Y).CH").is_file():
        raise SystemExit(f"Class(y)-Header fehlen unter {headers}. CLASSY_ROOT kann den Pfad festlegen.")
    for file in (*files, link_library):
        if not file.is_file():
            raise SystemExit(f"Referenzwerkzeug fehlt: {file}. Class(y) und Blinker 6 lokal bereitstellen.")
    for file in headers.iterdir():
        if file.suffix.upper() == ".CH":
            copyfile(file, work / file.name.upper())
    for file in files:
        copyfile(file, work / file.name)
    lib = work / "BL6LIB"
    lib.mkdir()
    copyfile(link_library, lib / link_library.name)


def run_original(case, emulator, *, read_from=None):
    work = run_directory(case.name)
    print(f"DOS-Lauf {work}", flush=True)
    if read_from is None:
        copy_sources(case, work, ("CHECK.PRG", *SOURCES.get(case.name, ())))
        for name in INPUT_FILES.get(case.name, ()):
            copyfile(case / name, work / name)
    else:
        copy_sources(case, work, ("READ.PRG",))
        (work / "READ.PRG").rename(work / "CHECK.PRG")
        copy_data_files(case, read_from, work)
    link_source = case if (case / "programm.lnk").is_file() else ROOT
    copy_sources(link_source, work, ("programm.lnk",))
    if case.name == "fall78":
        driver = Path(os.environ.get("CT53_WINDOW_DRIVER", LOCAL / "c/CATOOLS/LIB/CTUS.OBJ"))
        if not driver.is_file():
            raise SystemExit(f"Clipper-5.3-Fenstertreiber fehlt unter {driver}")
        copyfile(driver, work / "CTUS.OBJ")
    copy_sources(ROOT, work, ("programm.bat",))
    if (case / "CLASSY.BAT").is_file():
        copy_classy_tools(work)
        copy_sources(case, work, ("CLASSY.BAT",))
        run_dos(work, emulator, "CLASSY.BAT", timeout=30)
    elif (case / "SUPERCLS.BAT").is_file():
        supercls = Path(os.environ.get("SUPERCLASS_ROOT", LOCAL / "superclass"))
        for name in ("BIN/CLIPPER.EXE", "ETC/BLINKER.EXE", "LIB/SUPERCLS.LIB"):
            if not (supercls / name).is_file():
                raise SystemExit(f"SuperClass-Referenzwerkzeug fehlt: {supercls / name}. "
                                 "SUPERCLASS_ROOT kann den Pfad festlegen.")
        copy_sources(case, work, ("SUPERCLS.BAT",))
        run_dos(work, emulator, "SUPERCLS.BAT", timeout=30, drive_c=supercls.resolve(), read_only=True)
    elif (case / "FLIPPER.BAT").is_file():
        flipper = Path(os.environ.get("FLIPPER_ROOT", LOCAL / "flipper"))
        toolchain = Path(os.environ.get("FLIPPER_CLIPPER_ROOT", LOCAL / "superclass"))
        for directory, names in (
            (flipper, ("FLIP5.LIB", "CLIP50.LIB")),
            (toolchain, ("BIN/CLIPPER.EXE", "ETC/BLINKER.EXE", "LIB/CLIPPER.LIB", "LIB/LLIBCE.LIB")),
        ):
            for name in names:
                if not (directory / name).is_file():
                    raise SystemExit(f"Flipper-Referenzwerkzeug fehlt: {directory / name}. "
                                     "FLIPPER_ROOT und FLIPPER_CLIPPER_ROOT können die Pfade festlegen.")
        for name in ("FLIP5.LIB", "CLIP50.LIB"):
            copyfile(flipper / name, work / name)
        copy_sources(case, work, ("FLIPPER.BAT",))
        run_dos(work, emulator, "FLIPPER.BAT", timeout=30, drive_c=toolchain.resolve(), read_only=True)
    elif (case / "FATPROG.BAT").is_file():
        copy_sources(case, work, ("FATPROG.BAT",))
        run_dos(work, emulator, "FATPROG.BAT", timeout=60, fat_image=work / "WORK.IMG")
    else:
        fat_image = work / "WORK.IMG" if case.name == "fall80" else None
        run_dos(work, emulator, "PROGRAMM.BAT", timeout=30, fat_image=fat_image)
    require_dos_pass(work)
    link_log = (work / "LINK.LOG").read_bytes()
    compare("Blinker-Link", any(message in link_log for message in (
        b"BLINKER : link was successful", b"BLINKER : Linken war erfolgreich",
    )), True)
    return work


def copy_data_files(case, source, target):
    for name in EXCHANGES[case.name]:
        copyfile(source / name, target / name)


def compile_plypper(work, source, reference):
    work.mkdir()
    bytecode = work / "check.ply"
    label = f"{source.parent.name}/{source.name}"
    sources = [source]
    if source.name == "CHECK.PRG":
        sources.extend(source.parent / name for name in SOURCES[source.parent.name] if name.endswith(".PRG"))
    build = plypper(work, "compile", "-w", "-o", bytecode, *sources)
    compare(f"{label} Compilerdiagnosen", build.stderr, b"".join(diagnostics(reference / "COMPILE.LOG")))
    compare(f"{label} Compilerstatus", build.returncode, 0)
    return bytecode


def check_execution(work, bytecode, reference, label, *, expected_result=None, text_panel=False):
    options = ("--text-panel",) if text_panel else ()
    execution = plypper(work, "run", *options, bytecode)
    compare(f"{label} Runtime-Diagnosen", execution.stderr, b"")
    compare(f"{label} Programmstatus", execution.returncode, dos_status(reference, "Program"))
    if text_panel:
        frames = [json.loads(line) for line in execution.stdout.splitlines()]
        compare(f"{label} Grafik im Textpanel", any("graphics" in frame for frame in frames), True)
        compare(f"{label} Rückkehr in den Textmodus", bool(frames) and "graphics" not in frames[-1], True)
    else:
        compare(f"{label} Standardausgabe", execution.stdout, (reference / "RUN.LOG").read_bytes())
    result = (expected_result or reference / "RESULT.TXT").read_bytes()
    compare(f"{label} Ausgabe", (work / "RESULT.TXT").read_bytes(), result)
    return result


def check_program(work, case, reference, emulator=None):
    source = case / "CHECK.PRG"
    bytecode = compile_plypper(work, source, reference)
    for name in INPUT_FILES.get(case.name, ()):
        copyfile(case / name, work / name)
    expected = case / "erwartet" / "PLYPPER.TXT"
    known_difference = expected.is_file()
    if known_difference:
        compare(f"{case.name} Originalausgabe", (reference / "RESULT.TXT").read_bytes(),
                (expected.parent / "RESULT.TXT").read_bytes())
    result = check_execution(work, bytecode, reference, case.name,
                             expected_result=expected if known_difference else None,
                             text_panel=case.name in TEXT_PANEL_CASES)
    for name in TABLES.get(case.name, ()):
        compare(f"{case.name} DBF-Felder und Datensätze in {name}", dbf_layout(work / name), dbf_layout(reference / name))
    for name in OUTPUT_FILES.get(case.name, ()):
        compare(f"{case.name} Datei {name}", (work / name).read_bytes(), (reference / name).read_bytes())
    for name in MEM_FILES.get(case.name, ()):
        compare(f"{case.name} Variablen in {name}", mem_variables(work / name), mem_variables(reference / name))
    for name in FPT_HEADERS.get(case.name, ()):
        compare(f"{case.name} Blockgröße und Zeiger in {name}", (work / name).read_bytes()[:8], (reference / name).read_bytes()[:8])
    output = "Ausgabezeilen gemäß getrennten Sollwerten" if known_difference else "Ausgabezeilen bytegleich"
    print(f"Fall {case.name.removeprefix('fall')} bestanden. {len(result.splitlines())} {output}, Diagnosen und Status identisch.")
    if case.name in EXCHANGES:
        check_exchange(work, case, reference, emulator)


def check_exchange(work, case, reference, emulator):
    if emulator is None:
        original_reader = reference / "lesen"
    else:
        original_reader = run_original(case, emulator, read_from=reference)
    for name, data in (("eigene-dateien", work), ("dos-dateien", reference)):
        reader = work / name
        bytecode = compile_plypper(reader, case / "READ.PRG", original_reader)
        copy_data_files(case, data, reader)
        check_execution(reader, bytecode, original_reader, name)
        if case.name in WRITABLE_EXCHANGES:
            for table in TABLES[case.name]:
                compare(f"{name}: DBF nach Update", dbf_layout(reader / table), dbf_layout(original_reader / table))
    if emulator is not None:
        read_back = run_original(case, emulator, read_from=work)
        compare("DOS liest plypper", (read_back / "RESULT.TXT").read_bytes(),
                (original_reader / "RESULT.TXT").read_bytes())
        if case.name in WRITABLE_EXCHANGES:
            round_trip = run_original(case, emulator, read_from=work / "dos-dateien")
            compare("DOS liest von plypper geänderte Originaldateien",
                    (round_trip / "RESULT.TXT").read_bytes(), (original_reader / "RESULT.TXT").read_bytes())
        print(f"Fall {case.name[-2:]}. Die Dateien sind in beide Richtungen lesbar.")
    else:
        print(f"Fall {case.name[-2:]}. Die Dateien beider Systeme liefern denselben Inhalt.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="*", choices=tuple(SOURCES))
    parser.add_argument("--dos", action="store_true", help="Original mit Clipper und Blinker neu ausführen")
    parser.add_argument("--emulator", type=Path, default=os.environ.get("DOSBOX_X", PORTABLE))
    args = parser.parse_args()
    with TemporaryDirectory(prefix="plypper-programm-") as directory:
        for name in args.cases or SOURCES:
            case = ROOT / name
            reference = run_original(case, args.emulator) if args.dos else case / "erwartet"
            check_program(Path(directory) / name, case, reference, args.emulator if args.dos else None)


if __name__ == "__main__":
    main()
