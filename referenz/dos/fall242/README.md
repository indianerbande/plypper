# Case 242 · CLIPPER.LIB · Partial indexes and the DBF-only driver

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The program creates and reopens a partial NTX index for a specific record and checks a conditional NTX created with `INDEX ON … FOR`. It compares `OrdDescend()` on NTX and on a named CDX tag. It also calls `DBFOnly()`, uses `DbSetDriver("DBF")` and creates and opens a table without an index driver.

Run `python3 referenz/programm.py fall242` against the recording. Add `--dos` to rerun the original.
