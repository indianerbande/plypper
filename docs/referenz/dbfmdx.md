# DBFMDX.LIB

[Deutsch](dbfmdx.de.md) · [DBF file formats](../formate.md#dbf-indexes-and-memos)

Select the driver with `REQUEST DBFMDX` and `USE … VIA "DBFMDX"`, or with `RddSetDefault("DBFMDX")`. Plypper supports production indexes named after the DBF and separate `.MDX` files. Opening a DBF loads the tags from its flagged production index. `SET ORDER TO TAG` selects a tag. With this driver, `SET INDEX TO` replaces the list of open index files.

```clipper
REQUEST DBFMDX
USE ITEMS VIA "DBFMDX"
SET ORDER TO TAG BYCODE
IF DbSeek("AL")
   ? RecNo(), CODE
ENDIF
```

MDX tags can use character, numeric, and date keys, expressions, `UNIQUE`, `DESCENDING`, and `FOR`. Plypper follows the observed DOS seek rules. In a descending numeric tag, an integer search value can report a miss where the same value with decimal places reports a match. The DOS comparisons check the match flag and the record number.

The comparisons cover opening, creating, and deleting tags, updates to open index files, `REINDEX`, `PACK`, and exchange of dBASE IV DBT memos. If the DBF changed while an MDX was detached, reopening it and running `REINDEX` rebuilds its tags. Local tests check concurrent access and recovery after an interrupted commit. [Sort and seek](../../referenz/dos/fall211/README.md) · [Updates and file exchange](../../referenz/dos/fall212/README.md) · [Recovery test](../../tests/test_database_commit.py)

```sh
python3 referenz/dbfmdx.py
python3 referenz/dbfmdx.py --dos
```

For a fresh comparison, set `DBFMDX_ROOT` to a local installation with `LIB/DBFMDX.LIB` and `LIB/LLIBCE.LIB`. The run uses CA-Clipper 5.3, Blinker, and DOSBox-X. [DOS setup](../../referenz/dos/README.md)
