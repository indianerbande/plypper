# Case 216 · DBFBLOB · Standalone FlexFile store

[Deutsch](README.de.md) · [BLOB reference](../../../docs/referenz/dbfblob.md)

The programs create a standalone `RAW.DBV` with `DBFBLOB`. They import a binary file through `BLOBDirectImport()` and put its pointer in a nested root array. After reopening the file read-only, the comparison checks the root values, the length and type of the referenced block, the exact exported bytes and a 16-byte slice beginning at byte 65,000.

`python3 referenz/dbfblob.py` reads the recorded DOS file and creates another one in Plypper. With `--dos`, both runtimes independently create and read the other's file. [Indexed memo field comparison](../fall215/README.md)
