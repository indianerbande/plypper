# Case 220 · CLIPPER.LIB · Arrays, DBF metadata and record locks

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test checks the final array item, table extension, header and record sizes, and the header date with and without an open DBF. It locks individual records in a shared table, checks the order of the lock list, releases a single record and verifies the state after releasing all locks and after a file lock.

Run `python3 referenz/programm.py fall220`. Add `--dos` for a fresh comparison.
