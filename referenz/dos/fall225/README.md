# Case 225 · CLIPPER.LIB · Table, field and record information

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

This test compares `DbInfo()`, `DbFieldInfo()`, `DbRecordInfo()` and `FCount()` with the DBFNTX driver. It covers DBF and DBT metadata, field descriptions, filter text, record-buffer state, and locks in shared, exclusive, and read-only areas. `DbRecordInfo(DBRI_RECNO)` reports a position in the active NTX order without moving the physical cursor. With a single NTX order, an implicit query at end of file reports the index position of the first physical record.

The constants are available in `DBINFO.CH` and `DBSTRUCT.CH`. Existing BLOB operations use the same entry points. DOS file handles and additional driver-specific information codes remain open.

`python3 referenz/programm.py fall225` compares against the recorded results. Add `--dos` to repeat the comparison against the original.
