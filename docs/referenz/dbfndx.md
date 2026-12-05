# DBFNDX.LIB

[Deutsch](dbfndx.de.md) · [DBF file formats](../formate.md#dbf-indexes-and-memos)

Select the driver with `REQUEST DBFNDX` and `USE … VIA "DBFNDX"`, or with `RddSetDefault("DBFNDX")`. A table can open several separate `.NDX` files. `SET ORDER TO n` selects the active index.

```clipper
REQUEST DBFNDX
USE ITEMS VIA "DBFNDX" INDEX BYCODE
IF DbSeek("AL")
   ? RecNo(), CODE
ENDIF
```

Plypper reads and writes NDX pages with character, numeric, and date keys. Character keys use CP437. NDX stores numeric keys as little-endian floating-point values and date keys as Julian day numbers. Indexes can use expressions and `UNIQUE`. `DbSeek()` supports prefixes and soft seek. For this driver, CA-Clipper rejects `INDEX … DESCENDING` with `DBFNDX/0`. Plypper reports the same error.

The DOS comparisons cover opening and creating NDX files, key changes, appending, logical deletion, `REINDEX`, `PACK`, and DBT memo exchange. Plypper keeps attached NDX files consistent with the DBF and its memos during writes. Tests interrupt a local commit and verify recovery. [Sort and seek](../../referenz/dos/fall209/README.md) · [Updates and file exchange](../../referenz/dos/fall210/README.md) · [Recovery test](../../tests/test_database_commit.py)

```sh
python3 referenz/dbfndx.py
python3 referenz/dbfndx.py --dos
```

For a fresh comparison, set `DBFNDX_ROOT` to a local installation with `LIB/DBFNDX.LIB` and `LIB/LLIBCE.LIB`. The run uses CA-Clipper 5.3, Blinker, and DOSBox-X. [DOS setup](../../referenz/dos/README.md)
