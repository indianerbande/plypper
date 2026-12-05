# Case 219 · EXTEND.LIB · Time, strings, memos and exit keys

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test compares time conversion across midnight, numeric and string padding, signed modulus, phonetic keys, character classes for all 256 byte values, memo breaks and wrapping, and the exit-key values from `READKEY()`. The [OMF inventory](erwartet/EXPORTS.TXT) records all 190 public symbols in the original library.

Run `python3 referenz/programm.py fall219` for the recorded comparison. Add `--dos` to repeat it against the original.
