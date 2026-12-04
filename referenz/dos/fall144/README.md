# Case 144 · TPC profiles, transfer packets and mail merge

[Deutsch](README.de.md)

The original program calls the 16 TPC module procedures, queries DOS error names from −1 to 100 and builds a JoMod packet containing both a zero byte and byte 255. It reads all packet fields, changes one data byte and checks the stored and computed values. Other calls insert, change and delete memo lines, create an INI file with a backup and merge DBF fields into a letter. The comparison covers values returned by reference, restoration of the record pointer and closing a table opened by the merge.

The four written files are also compared byte for byte. `NEW.CFG` contains two section headers with identical visible spelling because the input sections were `a` and `A`. `NEW.SIK` holds the previous file. `SETUP.INI` and its backup `SETUP.BAK` include the DOS end-of-file marker.

The last section uses the CTGR driver and checks the fill character, monochrome palette and attributes of the title and interior.

```sh
python3 referenz/programm.py fall144
TPC_ROOT=/path/to/installation python3 referenz/programm.py --dos fall144
```

For a fresh comparison, supply the Clipper reference environment and a local TPC installation with `LIB/TPC.LIB`, `LIB/CT.LIB`, `LIB/SUPERCLS.LIB` and `OBJ/CTGR.OBJ`. The reference TPC binary has SHA-256 `c6e43357b6ff54efb1f4fa9678a8e3e78cf8241ca67fe7a8c133d3b514046242`. The runner creates a new directory for the DBF, profiles and backups. [Program](CHECK.PRG) · [Recorded DOS output](erwartet/RESULT.TXT) · [TPC function reference](../../../docs/referenz/tpc.md)
