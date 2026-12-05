# Case 239 · CLIPPER.LIB · Creating and maintaining CDX orders

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test builds a CDX tag from an explicit starting record and record count with a persistent FOR condition, then creates another tag with the default scope. It toggles a tag's custom flag with `DbOrderInfo()`, adds two entries for one record with `OrdKeyAdd()`, and removes one with `OrdKeyDel()`. The original derives those keys from the current record in this test. Finally, the test attaches a named tag from an external bag and checks the visible order list and record pointer.

Run `python3 referenz/programm.py fall239` against the recording. Add `--dos` to rerun the original.
