# Case 238 · CLIPPER.LIB · CDX order functions

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test checks order names, expressions, uniqueness, key counts and positions, and shifting focus between CDX tags. It exercises `OrdKeyGoto()` and `OrdSkipUnique()` with duplicates, a filter, invalid positions and EOF. It also checks the list operations and the errors reported by order functions when the work area is closed.

Run `python3 referenz/programm.py fall238` against the recording. Add `--dos` to rerun the original.
