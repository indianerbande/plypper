# Case 40 — Character positions

[Deutsch](README.de.md)

The reference was recorded with CA-Clipper 5.3 Intl. and CA-Clipper Tools 3.0 US/Canada in DOSBox-X 2026.10.01. `CT.LIB` matches the copy recorded in [SHA256SUMS](../SHA256SUMS).

The test checks all 256 byte values individually with `POSALPHA()`, `POSLOWER()`, and `POSUPPER()`. In this release with code page 437 and no additional country object linked, only ASCII letters count. `POSRANGE()` compares byte values with inclusive boundaries. Numeric boundaries are truncated to one byte. Reversing the bounds produces no match in the regular search. The inverted search finds the first byte after the starting offset.

All four functions return one-based positions, or zero when no match is found. The numeric starting offset is interpreted as an unsigned 16-bit value. The 47 output lines also cover empty and invalid arguments and embedded null bytes.

```sh
python referenz/programm.py fall40
python referenz/programm.py --dos fall40
```
