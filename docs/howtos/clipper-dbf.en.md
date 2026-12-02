# Create and export an inventory table

[Deutsch](clipper-dbf.md)

This example adds two items to a DBF, finds one item through an NTX index, and exports discounted items to a second DBF. It uses DBFNTX, the default driver. [Complete source](../../beispiele/clipper/artikel.prg)

## Build and run

You'll need a checkout and Python 3.10 or later. Build from the repository root. `run --artifact` starts this standalone bytecode file from its own directory, where it also creates the DBF and NTX files.

```sh
mkdir dbf-demo
python -m plypper compile -w -o dbf-demo/artikel.ply beispiele/clipper/artikel.prg
python -m plypper run --artifact dbf-demo/artikel.ply
```

The program prints the diskette's price and the number of items exported.

```text
Diskette 2.50
Exportierte Artikel: 1
```

## How it works

1. `DbCreate("ARTIKEL", aStruktur)` creates the fields `NR`, `NAME`, and `PREIS`. Each field is described by an array containing its name, type, total width, and number of decimal places.
2. `USE ARTIKEL EXCLUSIVE NEW` opens the table in a separate work area. Each `APPEND BLANK` adds an empty record. `REPLACE` sets its field values.
3. `INDEX ON NR TO ARTNR` creates `ARTNR.NTX` and selects it for lookups. `SEEK 10` searches for the numeric item number. `Found()` reports whether there was a match.
4. `COPY TO ANGEBOT FIELDS NR, NAME, PREIS FOR PREIS < 10` creates a DBF containing the selected fields and records. After opening the copy, `LastRec()` returns its record count.

Change the price limit in `COPY TO` to `20`, then build and run again in a fresh demo directory. The destination contains both items. [Command reference](../referenz/clipper-befehle.en.md#databases-and-work-areas) · [DBF and text formats](../formate.en.md#import-and-export-dbf-records)
