# Case 243 · CLIPPER.LIB · Field and memory variable blocks

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test creates set-get blocks with `FieldBlock()`, `FieldWBlock()` and `MemVarBlock()`. It checks field access in the current and fixed work areas, changes to both tables, and fixed-area block evaluation after closing and reopening a table. It also checks how a memory block resolves a shadowing private variable and reports released variables. A `NIL` argument reads the value. Field assignments return the supplied value even when storing it in the DBF truncates the text.

Run `python3 referenz/programm.py fall243` against the recording. Add `--dos` to rerun the original.
