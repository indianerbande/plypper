# Case 228 · CLIPPER.LIB · RDD startup order and filters

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The program requests the CA-Clipper drivers in an order different from initialization. It checks the resulting registration order, including the `DBFIV` and `_DBFCDX` parent drivers. It also checks the full, transfer and hidden type filters, numeric conversion, and the independence of successive arrays.

Run `python3 referenz/programm.py fall228` to compare with the recordings. Add `--dos` to repeat the comparison with the original CA-Clipper 5.3 drivers.
