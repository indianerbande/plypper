# Case 234 · CLIPPER.LIB · Index handles and paths

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test checks the lifetime of `DBOI_FILEHANDLE` handles when an index is detached or a work area is closed. NTX exposes a readable file handle. CDX uses one handle per bag, and low-level reads on that handle return EOF in the tested DOS driver. The test also compares `DBOI_FULLPATH` for a structural CDX and a CDX in a subdirectory. Handle numbers are compared by identity because they depend on the files in use.

Run `python3 referenz/programm.py fall234` against the recording. Add `--dos` to rerun the original.
