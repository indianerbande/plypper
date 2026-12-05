# Case 244 · CLIPPER.LIB · Symbols and work areas in field blocks

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test checks which names can produce field blocks before and after creating a table, how field names with trailing spaces are resolved, and the error for a known name absent from the current record. It also exercises numeric work area conversion and a block that resolves fields by name after the original work area is reused for a different table.

Run `python3 referenz/programm.py fall244` against the recording. Add `--dos` to rerun the original.
