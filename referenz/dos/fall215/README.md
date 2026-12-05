# Case 215 · DBFBLOB · Binary data in indexed memo fields

[Deutsch](README.de.md) · [BLOB reference](../../../docs/referenz/dbfblob.md)

The programs exchange a DBF, FPT and NTX with DOS. They import 69,641 bytes covering all 256 byte values, a second binary file under a record lock and an empty file. After reopening the table read-only, `DbSeek()` selects each record. The comparison checks the full bytes of all exports, including the empty result and append at the last byte of an existing destination.

`erwartet/EXPORTS.TXT` inventories 212 OMF public symbols from the original `DBFBLOB.LIB`. The field APIs in `BLOB.CH` map to `DbFilePut()` and `DbFileGet()`. This case links DBFMEMO for operations on DBF fields. [Standalone DBFBLOB comparison](../fall216/README.md)

Run both cases with `python3 referenz/dbfblob.py`. Add `--dos` to exchange newly produced files in both directions.
