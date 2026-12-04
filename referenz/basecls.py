#!/usr/bin/env python3
"""Check the BASECLS inventory and link the archived ClipCom 4 object both ways."""

import argparse
import os
from pathlib import Path
import re
from shutil import copyfile

from abnahme import compare
from dos.dio_exports import exports, members, records
from dos.lauf import LOCAL, PORTABLE, ROOT, run_directory, run_dos


def externals(obj):
    data = obj.read_bytes()
    names = set()
    for kind, start, end in records(data):
        if kind != 0x8C:
            continue
        position = start + 3
        while position < end - 1:
            stop = position + 1 + data[position]
            names.add(data[position + 1:stop].decode("ascii"))
            position = stop + (2 if data[stop] & 0x80 else 1)
    return names


def link_clipcom(obj, installation, emulator):
    work = run_directory("basecls-clipcom")
    print(f"DOS-Link {work}", flush=True)
    copyfile(obj, work / "CC4.OBJ")
    for library in ("BASECLS", "SUPERCLS", "CT", "TPC", "LLIBCE"):
        filename = library + ".LIB"
        copyfile(installation / "LIB" / filename, work / filename)
    copyfile(installation / "OBJ/CTGR.OBJ", work / "CTGR.OBJ")
    # These are the libraries available to resolve the CC4 references. No FLIPPER
    # symbols are needed by the archived object in either link.
    for stem, classes in (("BOTH", "BASECLS,SUPERCLS"), ("KERNEL", "SUPERCLS")):
        script = f"FILE CC4.OBJ,CTGR.OBJ\r\nOUTPUT {stem}.EXE\r\nMAP S,A\r\nLIBRARY CLIPPER,CT,TPC,{classes},LLIBCE\r\n"
        (work / f"{stem}.LNK").write_bytes(script.encode("ascii"))
    (work / "LINKER.BAT").write_bytes(
        b"@ECHO OFF\r\nSET PATH=C:\\CLIP53\\BIN;Z:\\\r\nSET LIB=C:\\CLIP53\\LIB;C:\\CATOOLS\\LIB\r\n"
        b"BLINKER @BOTH.LNK > BOTH.LOG\r\nBLINKER @KERNEL.LNK > KERNEL.LOG\r\n"
    )
    run_dos(work, emulator, "LINKER.BAT", timeout=40)
    maps = []
    for stem in ("BOTH", "KERNEL"):
        compare(f"{stem} linked", (work / f"{stem}.EXE").is_file(), True)
        link_map = (work / f"{stem}.MAP").read_text(encoding="cp437")
        maps.append(set(re.findall(r"^\s*[0-9A-F]+H\s+1\s+\d+\s+(\w+)\s+(\w+)\s*$", link_map, re.MULTILINE)))
    compare("ClipCom symbol owners with and without BASECLS", maps[0], maps[1])
    compare("ClipCom class constructor", ("NEWCLASSDE", "MAKER") in maps[0], True)
    return {f"{module} {name}" for name, module in maps[0]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dos", action="store_true", help="relink CC4.OBJ in DOSBox-X")
    parser.add_argument("--emulator", type=Path, default=os.environ.get("DOSBOX_X", PORTABLE))
    args = parser.parse_args()
    installation = Path(os.environ.get("BASECLS_ROOT", LOCAL / "basecls"))
    project = Path(os.environ.get("CLIPCOM4_ROOT", LOCAL / "clipcom4"))
    base, supercls = (installation / "LIB" / f"{name}.LIB" for name in ("BASECLS", "SUPERCLS"))
    extra = set(exports(base)) - set(exports(supercls))
    expected = ROOT / "fall188/erwartet"
    compare("BASECLS exports", exports(base), (expected / "EXPORTS.TXT").read_text().splitlines())
    compare("BASECLS additions", sorted(extra), (expected / "ADDED.TXT").read_text().splitlines())
    base_members, super_members = dict(members(base)), dict(members(supercls))
    identical = sorted(name for name, data in super_members.items() if data == base_members.get(name))
    compare("Byte-identical SuperClass modules", identical, ["BLOCKS", "CLASS", "METHS", "PMETHS", "PROT", "SETGET"])
    obj = project / "CC4.OBJ"
    calls = externals(obj)
    compare("ClipCom OMF function references", sorted(calls), (expected / "CLIPCOM.TXT").read_text().splitlines())
    compare("ClipCom references to added BASECLS functions", calls & {row.split()[1] for row in extra}, set())
    if args.dos:
        publics = link_clipcom(obj, installation, args.emulator)
        compare("ClipCom additional linked BASECLS symbols", publics & extra, set())
    print("ClipCom 4. Exportinventar und Objekt-Referenzen geprüft.")


if __name__ == "__main__":
    main()
