# Case 221 · EXTEND.LIB · Directory arrays and DOS paths

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test creates a subdirectory, opens a file using a DOS backslash path, and checks file metadata in preallocated `ADIR()` arrays. It also checks `MAKEDIR()` error codes and how `SET DEFAULT` affects `DEFPATH()` and `ADIR()`.

Run `python3 referenz/programm.py fall221`. Add `--dos` for a fresh comparison.
