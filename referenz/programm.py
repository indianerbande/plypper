#!/usr/bin/env python3
"""Compare a Clipper program with the recorded or freshly generated DOS result."""

import argparse
import json
import os
import re
from pathlib import Path
from shutil import copyfile
import struct
from tempfile import TemporaryDirectory

from abnahme import compare, dos_status, plypper
from dos.fat_image import create_diskette, diskette_label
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
    "fall136": (), "fall137": (), "fall138": (), "fall139": (), "fall140": (),
    "fall141": (), "fall142": (), "fall143": (),
    "fall144": (), "fall145": (), "fall146": (), "fall147": (), "fall148": (), "fall149": (),
    "fall150": (), "fall151": (), "fall152": (), "fall153": (), "fall154": (),
    "fall155": (), "fall156": (), "fall157": (), "fall158": (), "fall159": (),
    "fall160": (), "fall161": (), "fall162": (), "fall163": (), "fall164": (), "fall165": (),
    "fall168": (), "fall169": (), "fall171": (), "fall174": (), "fall175": (), "fall178": (),
    "fall179": (), "fall180": (), "fall182": (),
    "fall188": (), "fall189": (), "fall190": (), "fall191": (), "fall192": (), "fall193": (), "fall194": (),
    "fall195": (), "fall196": (), "fall197": (), "fall198": (), "fall199": (), "fall200": (), "fall201": (), "fall202": (), "fall203": (), "fall204": (), "fall205": (), "fall206": (),
    "fall219": (), "fall220": (), "fall221": (), "fall222": (), "fall223": (), "fall224": (), "fall225": (), "fall226": (), "fall227": (),
    "fall228": (), "fall229": (), "fall230": (), "fall231": (), "fall232": (), "fall233": (),
    "fall234": (), "fall235": (), "fall236": (), "fall237": (),
    "fall238": (), "fall239": (), "fall240": (), "fall241": (), "fall242": (),
    "fall243": (), "fall244": (), "fall245": (), "fall246": (), "fall247": (), "fall248": (),
    "fall249": (), "fall250": (), "fall251": (),
}
DIO_SOURCE_CASES = ("fall166", "fall167", "fall170", "fall172", "fall173", "fall176", "fall177",
                    "fall181", "fall183", "fall184", "fall185", "fall186", "fall187")
DIO_APPLICATION_MODULES = {
    "fall167": ("WCL32", "WCL78.PRG"),
    "fall172": ("WCL31", "WCL78.PRG"),
    "fall177": ("WCL30", "WCL78.PRG"),
    "fall183": ("FTS30", "FTSMLOAD.PRG"),
}
DIO52_CASES = {"fall168", "fall169", "fall170", "fall171", "fall172", "fall173"}
DIOLIB52_CASES = {"fall174", "fall175", "fall176", "fall177", "fall178"}
# Exercise the archives with the same unchanged Clipper programs.
SHARED_PROGRAMS = {"fall168": "fall164", "fall170": "fall166", "fall171": "fall165", "fall172": "fall167",
                   "fall179": "fall164", "fall180": "fall169", "fall181": "fall176", "fall182": "fall178",
                   "fall174": "fall164", "fall175": "fall169", "fall177": "fall167"}
DIO_CASES = {**dict.fromkeys(("fall164", "fall165", "fall166", "fall167"), "dio4cl53"),
             **dict.fromkeys(("fall179", "fall180", "fall181", "fall182", "fall183", "fall184", "fall185", "fall186", "fall187"), "dioclip5"),
             **dict.fromkeys(DIO52_CASES, "dio4cl52"), **dict.fromkeys(DIOLIB52_CASES, "diolib52")}
DIO_INVENTORIES = {"dio4cl53": "fall164", "dio4cl52": "fall168", "diolib52": "fall174", "dioclip5": "fall179"}
REICOM_CASES = {"fall160", "fall161", "fall162", "fall163"}
RCOOP_CASES = {"fall155", "fall156", "fall157", "fall158", "fall159"}
TPC_CASES = {"fall144", "fall145", "fall146", "fall147"}
BASECLS_CASES = {f"fall{number}" for number in range(188, 207)}
BASECLS_TIMED_KEYS = {
    "fall204": ("alt-o", "alt-t", "esc"),
    "fall206": ("alt-o", "enter", "enter", "alt-o", "enter", "esc", "s",
                "alt-o", "esc", "esc", "alt-o", "down", "enter", "alt-o", "right", "enter"),
}
OOP_CASES = {"fall148", "fall149", "fall150", "fall151", "fall152", "fall153", "fall154"}
RDD_ABORT_CASES = {"fall230", "fall232", "fall233"}
TIMED_CONSOLE_KEYS = {
    "fall248": ("enter", "right", "enter", "left", "enter", "tab", "enter", "g", "esc", " ",
                "enter", "enter", "enter", "b", "left", "enter"),
    "fall251": ("right", "q"),
}
TEXT_PANEL_CASES = {"fall125", "fall126", "fall127", "fall128", "fall129", "fall131", "fall133", "fall134", "fall135"}
TABLES = {
    "fall199": ("SAMPLE.DBF",), "fall200": ("SAMPLE.DBF",), "fall203": ("SAMPLE.DBF", "CHILD.DBF"),
    "fall185": ("SAMPLE.DBF",),
    "fall176": ("SAMPLE.DBF",), "fall181": ("SAMPLE.DBF",), "fall184": ("WORK.DBF",),
    "fall166": ("SAMPLE.DBF",), "fall170": ("SAMPLE.DBF",),
    "fall162": ("DEST.DBF",),
    "fall155": ("STOCK.DBF",), "fall159": ("COPIED.DBF",),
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
    "fall246": ("OTHER.TXT",), "fall247": ("PRINT.PRN",),
    "fall231": ("FIXED.TXT",),
    "fall190": ("OUTPUT.TXT",), "fall193": ("SCREEN.BIN",), "fall194": ("PAGE.TXT",),
    "fall195": ("SCREEN.BIN",), "fall196": ("SCREEN.BIN",), "fall204": ("SCREEN.BIN",), "fall206": ("SCREEN.BIN",),
    "fall187": ("PRINT.BIN", "OUTPUT.PRN", "CHOICE.PRN"),
    "fall179": ("WINDOWS.BIN",), "fall182": ("SCORE.BIN",), "fall183": ("MENU.BIN",),
    "fall184": ("FORMS.BIN",), "fall185": ("FORMS.BIN",), "fall186": ("OUTPUT.PRN",),
    "fall177": ("WCL.BIN",), "fall178": ("SCORE.BIN",),
    "fall173": ("SCORE.BIN",), "fall174": ("WINDOWS.BIN",),
    "fall168": ("WINDOWS.BIN",), "fall170": ("FORMS.BIN",), "fall172": ("WCL.BIN",),
    "fall164": ("WINDOWS.BIN",), "fall166": ("FORMS.BIN",), "fall167": ("WCL.BIN",),
    "fall160": ("MENUS.BIN",),
    "fall161": ("SCREENS.BIN",), "fall163": ("EDGES.BIN", "CASEMAP.BIN"),
    "fall162": ("CHECK.INI", "CHECK.IDX", "PANELS.BIN"),
    "fall156": ("SCREENS.BIN",), "fall157": ("WINDOWS.BIN",), "fall159": ("SCREENS.BIN", "DIALOGS.BIN", "DBWORK.BIN"),
    "fall158": ("CHECK.INI",),
    "fall150": ("WINDOWS.BIN",),
    "fall152": ("SCREENS.BIN",),
    "fall154": ("INPUT.BIN",),
    "fall144": ("SETUP.INI", "SETUP.BAK", "NEW.CFG", "NEW.SIK"),
    "fall100": ("FIXED.TXT", "PLAIN.TXT", "QUOTED.TXT"),
    "fall101": ("BLOCK.TXT", "TYPED.TXT", "PRINTED.PRN"),
    "fall102": ("DISPA.TXT", "DISPB.TXT", "LISTA.TXT", "LISTB.TXT"),
    "fall106": ("NUMBERS.TXT",), "fall112": ("REPORT.TXT", "LABELS.TXT"), "fall126": ("SAMPLE.PIC",),
    "fall135": ("FOUR.PIC",),
    "fall138": ("KEYS.Q",), "fall139": ("OUT.PRN", "NORMAL.PRN"),
}
MEM_FILES = {"fall105": ("ALLVARS.MEM", "EXCEPT.MEM", "LIKEVAR.MEM", "NOVARS.MEM", "SELECTED.MEM")}
FPT_HEADERS = {"fall106": ("NOTES.FPT",)}
EXCHANGES = {
    "fall241": ("FOX.DBF", "BYCODE.NTX"),
    "fall236": ("FOX.DBF", "FOX.CDX"),
    "fall162": ("CHECK.DBX", "CHECK.DBT", "CHECK.IDX", "DEST.DBF"),
    "fall155": ("STOCK.DBF", "BYCOD.NTX"),
    "fall157": ("TEST.DBF", "TEST.DBT", "TEST.NTX"),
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


# Physical keys in case 136 reach CTUS through the keyboard controller.
# Each group ends with Scroll Lock and a letter returned to the calling program.
WINDOW_KEYS = ("right down", "right right left down up", "pageup", "left down esc", "right", "right",
               "up left", "up left", "keypad-plus")
WINDOW_INPUT = {
    "right": (0x4d, b"\x1b[C"), "left": (0x4b, b"\x1b[D"), "up": (0x48, b"\x1b[A"),
    "down": (0x50, b"\x1b[B"), "pageup": (0x49, b"\x1b[5~"), "esc": (0x01, b"\x1b"),
    "keypad-plus": (0x4e, b"\x1bOk"), "scroll-lock": (0x46, b"\x1b[57359u"), "a": (0x1e, b"a"),
}


def window_input():
    return [WINDOW_INPUT[key] for group in WINDOW_KEYS for key in (*group.split(), "scroll-lock", "a")]


def run_original(case, emulator, *, read_from=None, compare_rcoop=False):
    work = run_directory(case.name)
    print(f"DOS-Lauf {work}", flush=True)
    if read_from is None:
        copy_sources(case.with_name(SHARED_PROGRAMS.get(case.name, case.name)), work, ("CHECK.PRG", *SOURCES.get(case.name, ())))
        for name in INPUT_FILES.get(case.name, ()):
            copyfile(case / name, work / name)
    else:
        copy_sources(case, work, ("READ.PRG",))
        (work / "READ.PRG").rename(work / "CHECK.PRG")
        copy_data_files(case, read_from, work)
    link_source = case if (case / "programm.lnk").is_file() else ROOT
    if case.name in DIO_CASES:
        copy_sources(link_source, work, ("programm.lnk",))
        installation = Path(os.environ.get("DIO4CL53_ROOT", LOCAL / "dio4cl53"))
        from dos.dio_exports import exports
        profile = DIO_CASES[case.name]
        library = profile.upper() + ".LIB"
        if profile == "dio4cl53":
            archive = installation / "LIB" / library
        else:
            archive = Path(os.environ.get(profile.upper() + "_LIB", LOCAL / profile / library))
        inventory = ROOT / DIO_INVENTORIES[profile] / "erwartet/EXPORTS.TXT"
        compare(f"{archive.name} publics", exports(archive), inventory.read_text().splitlines())
        copyfile(archive, work / library)
        if case.name == "fall187":
            from dos.dio_print_reference import write_compatible_print_object
            write_compatible_print_object(archive, work / "DIOPRINT.OBJ")
        for library in ("REICOM", "CT", "LLIBCE"):
            source = installation / "LIB" / (library + ".LIB")
            copyfile(source, work / source.name)
    elif case.name in RCOOP_CASES or case.name in REICOM_CASES:
        library = "REICOM" if case.name in REICOM_CASES and not compare_rcoop else "RCOOP"
        variable = library + "_ROOT"
        default_root = os.environ.get("REICOM_ROOT", LOCAL / "reicom") if compare_rcoop else LOCAL / library.lower()
        installation = Path(os.environ.get(variable, default_root))
        script = "rcoop.lnk" if compare_rcoop else "programm.lnk"
        copy_sources(link_source, work, (script,))
        if compare_rcoop:
            (work / script).rename(work / "programm.lnk")
        files = [f"LIB/{library}.LIB", "LIB/CT.LIB", "INCLUDE/REICOM.CH"]
        if library == "RCOOP":
            files.extend(["LIB/SUPERCLS.LIB", "INCLUDE/RCOOP.CH"])
        for filename in files:
            origin = installation / filename
            if not origin.is_file():
                raise SystemExit(f"{library}-Referenzdatei fehlt: {origin}. {variable} kann den Pfad festlegen.")
            copyfile(origin, work / origin.name)
    elif case.name in BASECLS_CASES:
        from dos.dio_exports import exports

        installation = Path(os.environ.get("BASECLS_ROOT", LOCAL / "basecls")) / "LIB"
        archive = installation / "BASECLS.LIB"
        inventory = ROOT / "fall188/erwartet/EXPORTS.TXT"
        compare("BASECLS.LIB publics", exports(archive), inventory.read_text().splitlines())
        copy_sources(link_source, work, ("programm.lnk",))
        for name in ("BASECLS.LIB", "SUPERCLS.LIB", "CT.LIB", "LLIBCE.LIB"):
            copyfile(installation / name, work / name)
    elif case.name in TPC_CASES or case.name in OOP_CASES:
        library = "OOP" if case.name in OOP_CASES else "TPC"
        variable = library + "_ROOT"
        installation = Path(os.environ.get(variable, LOCAL / library.lower()))
        linker_script = case / "programm.lnk" if link_source == case else ROOT / "TPC.LNK"
        copy_sources(linker_script.parent, work, (linker_script.name,))
        if linker_script.name != "programm.lnk":
            (work / linker_script.name).rename(work / "programm.lnk")
        files = ["LIB/TPC.LIB", "LIB/CT.LIB", "LIB/SUPERCLS.LIB"]
        if library == "OOP":
            files.append("LIB/OOP.LIB")
            if case.name == "fall154":
                files.append("INCLUDE/OOP.CH")
        if b"CTGR.OBJ" in linker_script.read_bytes().upper():
            files.append("OBJ/CTGR.OBJ")
        for name in files:
            if not (installation / name).is_file():
                raise SystemExit(f"{library}-Referenzdatei fehlt: {installation / name}. {variable} kann den Pfad festlegen.")
            copyfile(installation / name, work / Path(name).name)
    else:
        copy_sources(link_source, work, ("programm.lnk",))
    if case.name == "fall229":
        from dos.dio_exports import members

        # Link just the dynamic providers, without the REQUEST startup modules.
        archive = LOCAL / "c/CLIP53/LIB/CLIPPER.LIB"
        wanted = {"SDFDYN", "DELIMDYN"}
        providers = {name: data for name, data in members(archive) if name in wanted}
        if providers.keys() != wanted:
            raise SystemExit(f"RDD-Referenzmodule fehlen in {archive}: {', '.join(sorted(wanted - providers.keys()))}")
        for name, data in providers.items():
            (work / f"{name}.OBJ").write_bytes(data)
    if b"CTUS.OBJ" in (work / "programm.lnk").read_bytes().upper():
        driver = Path(os.environ.get("CT53_WINDOW_DRIVER", LOCAL / "c/CATOOLS/LIB/CTUS.OBJ"))
        if not driver.is_file():
            raise SystemExit(f"Clipper-5.3-Fenstertreiber fehlt unter {driver}")
        copyfile(driver, work / "CTUS.OBJ")
    copy_sources(ROOT, work, ("programm.bat",))
    if case.name == "fall246":
        from dos.redirect import stderr_launcher

        (work / "RUNERR.COM").write_bytes(stderr_launcher("CHECK.EXE", "STDERR.LOG"))
        batch = work / "programm.bat"
        batch.write_bytes(batch.read_bytes().replace(b"CHECK.EXE > RUN.LOG", b"RUNERR.COM > RUN.LOG"))
    if case.name in TIMED_CONSOLE_KEYS:
        from tastenlauf import key_bytes, timer_program

        keys = tuple(key_bytes(key)[0] for key in TIMED_CONSOLE_KEYS[case.name])
        (work / "KEYS.COM").write_bytes(timer_program(keys, first_key_ticks=36))
        batch = work / "programm.bat"
        batch.write_bytes(batch.read_bytes().replace(b"CHECK.EXE > RUN.LOG", b"KEYS.COM\r\nCHECK.EXE > RUN.LOG"))
    if case.name in RDD_ABORT_CASES:
        batch = work / "programm.bat"
        batch.write_bytes(batch.read_bytes().replace(b"IF ERRORLEVEL 8", b"IF ERRORLEVEL 2")
                          .replace(b"IF NOT ERRORLEVEL 7", b"IF NOT ERRORLEVEL 1")
                          .replace(b"Program ERRORLEVEL=7", b"Program ERRORLEVEL=1"))
    if case.name in ("fall136", "fall154", "fall159", "fall160"):
        from tastenlauf import timer_program

        if case.name == "fall136":
            keys = [scan for scan, _ in window_input()]
        elif case.name == "fall160":
            keys = [0x3c, 0x50, 0x1c, 0x3c, 0x01, 0x1c, 0x1c]
        elif case.name == "fall154":
            keys = [0x2d, 0x15, 0x1c]
        else:
            keys = [0x50, 0x1c, 0x01]  # Down and Enter in Popup(), then Escape in Popup2().
        scans = [code for scan in keys for code in (scan, scan | 0x80)]
        (work / "KEYS.COM").write_bytes(timer_program(scans, first_key_ticks=24, scan_codes=True))
        batch = work / "programm.bat"
        batch.write_bytes(batch.read_bytes().replace(b"CHECK.EXE > RUN.LOG", b"KEYS.COM\r\nCHECK.EXE > RUN.LOG"))
    if case.name in BASECLS_TIMED_KEYS:
        from tastenlauf import key_bytes, timer_program

        # BarMenu clears typeahead at the start of Execute().
        keys = tuple(key_bytes(key)[0] for key in BASECLS_TIMED_KEYS[case.name])
        (work / "KEYS.COM").write_bytes(timer_program(keys, first_key_ticks=24))
        batch = work / "programm.bat"
        batch.write_bytes(batch.read_bytes().replace(b"CHECK.EXE > RUN.LOG", b"KEYS.COM\r\nCHECK.EXE > RUN.LOG"))
    if case.name in DIO_APPLICATION_MODULES:
        module = dio_application_module(case.name)
        copyfile(module, work / module.name)
        batch = (ROOT / "fall167/WCL.BAT").read_bytes().replace(b"WCL78", module.stem.encode("ascii"))
        if case.name == "fall183":
            # The Fax/Telex release build compiles FTSMLOAD with /M and no /W.
            batch = batch.replace(b"/M /W", b"/M")
        batch = batch.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        (work / "MODULE.BAT").write_bytes(batch)
        run_dos(work, emulator, "MODULE.BAT", timeout=30)
    elif (case / "CLASSY.BAT").is_file():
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
        image = work / "WORK.IMG"
        if case.name == "fall143":
            create_diskette(image)
        run_dos(work, emulator, "FATPROG.BAT", timeout=60, fat_image=image)
    else:
        fat_image = work / "WORK.IMG" if case.name in ("fall80", "fall223") else None
        if case.name == "fall223":
            create_diskette(fat_image)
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


def dio_application_module(case):
    version, filename = DIO_APPLICATION_MODULES[case]
    variable = version + "_SOURCE"
    path = Path(os.environ.get(variable, LOCAL / version.lower() / "SOURCE")) / filename
    if not path.is_file():
        raise SystemExit(f"{filename} fehlt unter {path.parent}. {variable} kann den Pfad festlegen.")
    return path.resolve()


def compile_plypper(work, source, reference, *, case=None):
    work.mkdir()
    bytecode = work / "check.ply"
    case = case or source.parent.name
    label = f"{case}/{source.name}"
    sources = [source]
    options = []
    expected = diagnostics(reference / "COMPILE.LOG")
    if source.name == "CHECK.PRG":
        sources.extend(source.parent / name for name in SOURCES.get(case, ()) if name.endswith(".PRG"))
    if case in DIO_SOURCE_CASES:
        root = Path(os.environ.get("DIO4CL53_ROOT", LOCAL / "dio4cl53"))
        if DIO_CASES[case] == "dioclip5":
            option, variable, default = "--dioclip5-sources", "DIOLIB52_SOURCES", LOCAL / "diolib52"
        elif case in DIOLIB52_CASES:
            option, variable, default = "--diolib52-sources", "DIOLIB52_SOURCES", LOCAL / "diolib52"
        elif case in DIO52_CASES:
            option, variable, default = "--dio52-sources", "DIO4CL52_SOURCES", LOCAL / "dio4cl52/PRG"
        else:
            option, variable, default = "--dio-sources", "DIO4CL53_SOURCES", root / "PRG"
        sources_dir = Path(os.environ.get(variable, default)).resolve()
        options.extend((option, sources_dir, "-I", (root / "INCLUDE").resolve()))
    if case in DIO_APPLICATION_MODULES:
        module = dio_application_module(case)
        sources.append(module)
        expected.extend(diagnostics(reference / module.with_suffix(".LOG").name))
    warnings = () if case == "fall183" else ("-w",)
    build = plypper(work, "compile", *warnings, *options, "-o", bytecode, *sources)
    compare(f"{label} Compilerdiagnosen", build.stderr, b"".join(expected))
    compare(f"{label} Compilerstatus", build.returncode, 0)
    return bytecode


def check_execution(work, bytecode, reference, label, *, expected_result=None, expected_stderr=b"",
                    text_panel=False, input_bytes=None, environment=None):
    options = ("--text-panel",) if text_panel else ()
    execution = plypper(work, "run", *options, bytecode, input_bytes=input_bytes, environment=environment)
    compare(f"{label} Runtime-Diagnosen", execution.stderr, expected_stderr)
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
    source = case.with_name(SHARED_PROGRAMS.get(case.name, case.name)) / "CHECK.PRG"
    bytecode = compile_plypper(work, source, reference, case=case.name)
    if case.name == "fall219" and emulator is not None:
        from dos.dio_exports import exports
        library = LOCAL / "c/CLIP53/LIB/EXTEND.LIB"
        compare("EXTEND.LIB exports", exports(library),
                (case / "erwartet" / "EXPORTS.TXT").read_text().splitlines())
    if case.name == "fall224" and emulator is not None:
        inventory = (ROOT / "fall219/erwartet/EXPORTS.TXT").read_text().splitlines()
        expected = [line.split()[1] for line in inventory if line.startswith("_COLOR ")]
        link_map = (reference / "CHECK.MAP").read_text(encoding="cp437")
        symbols = re.findall(r"^\s*[0-9A-F]+H\s+1\s+\d+\s+(\w+)\s+_COLOR\s*$", link_map, re.MULTILINE)
        compare("EXTEND.LIB _COLOR linker exports", sorted(symbols), expected)
    if case.name in ("fall166", "fall170", "fall176", "fall181") and emulator is not None:
        profile = DIO_CASES[case.name]
        native_modules = {"DIODATES"} if profile == "dio4cl53" else {"DIODATES", "DIORTNS"}
        inventory = (ROOT / DIO_INVENTORIES[profile] / "erwartet/EXPORTS.TXT").read_text().splitlines()
        link_map = (reference / "CHECK.MAP").read_text(encoding="cp437")
        resident = set(re.findall(r"^\s*[0-9A-F]+:[0-9A-F]+\s+Res\s+(\w+)\s*$", link_map, re.MULTILINE))
        publics = re.findall(r"^\s*[0-9A-F]+H\s+1\s+\d+\s+(\w+)\s+(\w+)\s*$", link_map, re.MULTILINE)
        modules = {line.split()[0] for line in inventory}
        compare("DIO Clipper linker exports", sorted(f"{mod} {name}" for name, mod in publics if mod in modules),
                [line for line in inventory if line.split()[0] not in native_modules])
        c_names = {line.split()[1].upper() for line in inventory if line.split()[0] in native_modules}
        compare("DIO resident C symbols", c_names - resident, set())
    if case.name == "fall150" and emulator is not None:
        link_map = (reference / "CHECK.MAP").read_text(encoding="cp437")
        exports = re.findall(r"^\s*[0-9A-F]+H\s+1\s+\d+\s+(\w+)\s+OOP\s*$", link_map, re.MULTILINE)
        compare("OOP.LIB linker exports", sorted(set(exports)), (case / "erwartet/EXPORTS.TXT").read_text().splitlines())
    if case.name in ("fall158", "fall160") and emulator is not None:
        expected_exports = (case / "erwartet" / "EXPORTS.TXT").read_text().splitlines()
        modules = {line.split()[0] for line in expected_exports}
        link_map = (reference / "CHECK.MAP").read_text(encoding="cp437")
        publics = re.findall(r"^\s*[0-9A-F]+H\s+1\s+\d+\s+(\w+)\s+(\w+)\s*$", link_map, re.MULTILINE)
        compare(f"{case.name} linker exports", sorted(f"{mod} {sym}" for sym, mod in publics if mod in modules), expected_exports)
    for name in INPUT_FILES.get(case.name, ()):
        copyfile(case / name, work / name)
    expected = case / "erwartet" / "PLYPPER.TXT"
    known_difference = expected.is_file()
    if known_difference:
        compare(f"{case.name} Originalausgabe", (reference / "RESULT.TXT").read_bytes(),
                (expected.parent / "RESULT.TXT").read_bytes())
    link = case / "programm.lnk"
    ct53 = link.is_file() and b"CT53.LIB" in link.read_bytes().upper()
    environment = {"PLYPPER_CT_LIBRARY": "CT53" if ct53 else "CT"}
    if case.name in DIO_CASES:
        environment["PLYPPER_LIBRARY_PROFILE"] = DIO_CASES[case.name]
    elif case.name in REICOM_CASES:
        environment["PLYPPER_LIBRARY_PROFILE"] = "reicom"
    elif case.name in RCOOP_CASES:
        environment["PLYPPER_LIBRARY_PROFILE"] = "rcoop"
    elif case.name in TPC_CASES:
        environment["PLYPPER_LIBRARY_PROFILE"] = "tpc"
    elif case.name in BASECLS_CASES:
        environment["PLYPPER_LIBRARY_PROFILE"] = "basecls"
    elif case.name in OOP_CASES:
        environment["PLYPPER_LIBRARY_PROFILE"] = "oop"
        environment["PLYPPER_OOP_DESKTOP"] = "installed"
    if case.name in ("fall143", "fall223"):
        image = work / "WORK.IMG"
        create_diskette(image)
        environment["PLYPPER_FAT_A"] = str(image)
    if case.name == "fall223":
        environment["PLYPPER_LIBRARY_PROFILE"] = "extend"
        environment["PLYPPER_FAT_B"] = str(work / "ABSENT.IMG")
    input_bytes = None
    if case.name in TIMED_CONSOLE_KEYS:
        from tastenlauf import key_bytes

        input_bytes = b"".join(key_bytes(key)[1] for key in TIMED_CONSOLE_KEYS[case.name])
    elif case.name == "fall136":
        input_bytes = b"".join(data for _, data in window_input())
    elif case.name == "fall154":
        input_bytes = b"xy\r"
    elif case.name == "fall160":
        input_bytes = b"\x1bOQ\x1b[B\r\x1bOQ\x1b\r\r"
    elif case.name == "fall159":
        input_bytes = b"\x1b[B\r\x1b"
    elif case.name in BASECLS_TIMED_KEYS:
        from tastenlauf import key_bytes

        input_bytes = b"".join(key_bytes(key)[1] for key in BASECLS_TIMED_KEYS[case.name])
    stderr = b""
    if case.name in RDD_ABORT_CASES:
        stderr = (case / "erwartet" / "PLYPPER.ERR").read_bytes()
    elif case.name == "fall246":
        stderr = (reference / "STDERR.LOG").read_bytes()
    result = check_execution(work, bytecode, reference, case.name, environment=environment,
                             expected_stderr=stderr,
                             expected_result=expected if known_difference else None,
                             text_panel=case.name in TEXT_PANEL_CASES, input_bytes=input_bytes)
    if case.name == "fall160":
        alternate = run_original(case, emulator, compare_rcoop=True) if emulator is not None else reference
        recorded = case / "erwartet" / "RCOOP.TXT"
        if emulator is not None:
            compare("fall160 RCOOP original output", (alternate / "RESULT.TXT").read_bytes(), recorded.read_bytes())
            compare("fall160 REICOM/RCOOP DOS screens", (alternate / "MENUS.BIN").read_bytes(),
                    (reference / "MENUS.BIN").read_bytes())
        other_work = work / "rcoop"
        other_work.mkdir()
        check_execution(other_work, bytecode, alternate, "fall160 RCOOP", expected_result=recorded,
                        environment={"PLYPPER_LIBRARY_PROFILE": "rcoop"}, input_bytes=input_bytes)
        compare("fall160 RCOOP screens", (other_work / "MENUS.BIN").read_bytes(), (alternate / "MENUS.BIN").read_bytes())
    if case.name == "fall143":
        disk_label = (diskette_label(reference / "WORK.IMG") if emulator is not None
                      else (reference / "FATLABEL.BIN").read_bytes())
        compare("fall143 FAT-Bootsektor und Volume-Verzeichniseintrag", diskette_label(image), disk_label)
    for name in TABLES.get(case.name, ()):
        compare(f"{case.name} DBF-Felder und Datensätze in {name}", dbf_layout(work / name), dbf_layout(reference / name))
    for name in OUTPUT_FILES.get(case.name, ()):
        compare(f"{case.name} Datei {name}", (work / name).read_bytes(), (reference / name).read_bytes())
    if case.name == "fall159":
        # The DOS clock supplies the timestamp. Compare all remaining bytes, including stack lines.
        stamp = rb"(?m)^(Error: )\d{2}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}\r$"
        logs = []
        for directory in (work, reference):
            data, count = re.subn(stamp, rb"\1<clock>\r", (directory / "ERRFILE.LOG").read_bytes())
            compare("fall159 error timestamp", count, 1)
            logs.append(data)
        compare("fall159 error log", *logs)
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
        profile = None
        if case.name in RCOOP_CASES or case.name in REICOM_CASES:
            profile = {"PLYPPER_LIBRARY_PROFILE": "reicom" if case.name in REICOM_CASES else "rcoop"}
        check_execution(reader, bytecode, original_reader, name, environment=profile)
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
        print(f"Fall {case.name.removeprefix('fall')}. Die Dateien sind in beide Richtungen lesbar.")
    else:
        print(f"Fall {case.name.removeprefix('fall')}. Die Dateien beider Systeme liefern denselben Inhalt.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="*", choices=(*SOURCES, *DIO_SOURCE_CASES))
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
