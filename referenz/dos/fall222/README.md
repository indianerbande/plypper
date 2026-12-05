# Case 222 · CA-Clipper · Memo positions

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

This test compares `MLPos()`, `MLCToPos()` and `MPosToLC()` with CA-Clipper 5.3. It tests line starts and conversion between byte positions and formatted rows and columns with word wrapping, hard and soft line breaks, tabs, and OEM bytes. Byte positions and rows are one-based, and columns are zero-based. The test also checks return values at the end of the string, on empty lines, and with omitted arguments.

The original `MLCToPos()` returns 1 for widths below five columns. Large column values can reach past a computed word wrap. A break marker stored in the text ends the search. A negative tab width can trigger 16-bit overflow in DOS, producing column values such as 65534. That behavior is only partially reproduced.

`python3 referenz/programm.py fall222` compares against the recorded results. Add `--dos` to repeat the comparison against the original.
