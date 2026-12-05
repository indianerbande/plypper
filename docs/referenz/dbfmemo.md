# DBFMEMO.LIB

[Deutsch](dbfmemo.de.md) · [DBF file formats](../formate.md#dbf-indexes-and-memos)

Use `REQUEST DBFMEMO` and initialize the base driver with `MemoSetSuper("DBFNTX")`. Select the memo driver with `RddSetDefault("DBFMEMO")` or `USE … VIA "DBFMEMO"`. In the tested CA-Clipper 5.3 build, `MemoSetSuper()` returns the previous base driver. Calling it without an argument returns the current one. `RddName()` on the open table returns `DBFNTX`, and `IndexExt()` returns `.NTX`. Initialize the inheritance chain once at startup, as described in the [CA-Clipper reference](https://harbour.github.io/doc/clc53.html#memosetsuper).

```clipper
REQUEST DBFMEMO
REQUEST DBFNTX
FIELD CODE, NOTE

RddSetDefault("DBFMEMO")
MemoSetSuper("DBFNTX")
SET MFILEEXT TO ".FPT"

DbCreate("ITEMS", {{"CODE", "C", 8, 0}, {"NOTE", "M", 10, 0}})
USE ITEMS EXCLUSIVE
APPEND BLANK
REPLACE CODE WITH "ALPHA", NOTE WITH "Memo text"
INDEX ON CODE TO BYCODE
IF DbSeek("ALPHA")
   ? NOTE
ENDIF
```

With `DBFNTX` as the base driver, the default extension is `.DBV`. Set `MFILEEXT` before creating or reopening the table to use `.FPT` instead. Both extensions use FlexFile 3 text storage in this driver combination. The DBF uses header byte `0x83` and stores decimal memo block numbers in its records. DOS and Plypper may allocate different block numbers for the same text.

The DOS cases cover reading and creating tables in both runtimes, updating memos and an indexed field under record locks, and reopening the files in the other runtime. They compare the full memo payload, including NUL, DOS EOF and a CP437 character, and the navigation results for exact, prefix and soft seeks. The compatibility coverage is text memo fields. The [BLOB reference](dbfblob.md) documents additional DOS comparisons with binary data. FlexFile free-space reuse remains open. [Creation and reads](../../referenz/dos/fall213/README.md) · [Shared updates and readback](../../referenz/dos/fall214/README.md)

```sh
python3 referenz/dbfmemo.py
python3 referenz/dbfmemo.py --dos
```

For a fresh comparison, set `DBFMEMO_ROOT` to a local installation with `LIB/DBFMEMO.LIB` and `LIB/LLIBCE.LIB`. The run uses CA-Clipper 5.3, Blinker and DOSBox-X. [DOS setup](../../referenz/dos/README.md)
