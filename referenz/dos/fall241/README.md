# Case 241 · CLIPPER.LIB · Default drivers and conditional NTX indexes

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test compares `DbSetDriver()`, default-driver errors and `RddName()` with area selectors. It then uses `OrdCondSet()` and `OrdCreate()` to store a FOR condition in an NTX index, rebuilds the order and changes two records so that one enters the condition and the other leaves it. The reader checks the saved expression and the remaining keys and record numbers.

With `--dos`, DOS and Plypper also read the freshly created files from one another.

Run `python3 referenz/programm.py fall241` against the recording. Add `--dos` to rerun the original.
