# Case 231 · CLIPPER.LIB · Implicit transfer driver registration

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

`COPY TO … SDF` links the SDF driver, which appears in `RddList(RDT_TRANSFER)` at startup. The `DELIMITED` statement inside `IF .F.` contributes no driver. The test compares the list before and after the transfer and the bytes written to the SDF file.

Run `python3 referenz/programm.py fall231` to compare with the recording. Add `--dos` to run the original.
