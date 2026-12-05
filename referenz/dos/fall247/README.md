# Case 247 · CLIPPER.LIB · Screen and printer output

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test reads screen characters and VGA attributes after `DevOut()` and `DevOutPict()`. It checks numeric, logical and uppercase pictures, empty and invalid pictures, an explicit color, and output with `SET CONSOLE OFF`. The logical column advances by the full width of the value at the right edge and from negative start coordinates. `DevPos()` returns its first argument.

With `SET DEVICE TO PRINTER`, the test compares `PRow()` and `PCol()` after positioning and writing. It also compares the bytes in `PRINT.PRN`, including the margin, spaces, CRLF, the form feed used when `DevPos()` moves to an earlier row, and control bytes written directly by `DevOut()`. `DevOutPict()` uses Plypper's supported `Transform()` formats.

Run `python3 referenz/programm.py fall247` against the recording. Add `--dos` to rerun the original.
