# Original DBFCDX reference

[Deutsch](README.md)

CA-Clipper 5.3 Intl. creates a table with character, numeric, and memo fields and links `DBFCDX.LIB` and `_DBFCDX.LIB`. The active driver identifies itself as `_DBFCDX`. A structural CDX holds the BYNAME and BYQTY tags. The driver loads both tags automatically when the table reopens. The test checks ordering, `SEEK`, a key change in both tags, and the updated memo.

```sh
python3 referenz/dbfcdx.py
```

The run compares 13 result lines, the DBF field layout and records, and the exact bytes of the CDX and FPT files. The original files serve as sample inputs for the format. [Cases 66](../fall66/README.en.md), [67](../fall67/README.en.md), [68](../fall68/README.en.md), and [69](../fall69/README.en.md) verify the implemented DBFCDX driver with file interchange in both directions.
