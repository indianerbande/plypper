# Case 86 — Frames and screen regions

[Deutsch](README.de.md)

`@ … BOX` draws a frame with eight border characters and an optional ninth fill character. The case checks short and empty frames, numeric frame styles, the current text color, and a `COLOR` specification. It also covers single-row and single-column frames, swapped corner coordinates, and drawing at the edge of the screen.

`@ … CLEAR TO` fills the visible rectangle with spaces in the current text color and moves the cursor to the specified upper-left corner. The log also covers clearing a single cell, swapped coordinates, and rectangles extending beyond the screen.

All 71 output lines with screen characters, VGA attributes, and cursor positions match CA-Clipper 5.3 Intl. in DOSBox-X, as do the compiler diagnostics and program exit status.

```sh
python3 referenz/programm.py fall86
python3 referenz/programm.py --dos fall86
```
