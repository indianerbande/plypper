# Case 87 — Selection lists with ACHOICE()

[Deutsch](README.de.md)

`ACHOICE()` displays a list in the text window and returns the original one-based position of the selection. Esc and the Left and Right keys cancel with `0`. The case checks lists of up to 120 entries, disabled rows, logical and macro-based selection flags, initial position and window row, the arrow and Page keys, Home and End with and without Ctrl, and initial-letter search with wraparound. It also covers empty lists, empty entries, and clipping to window width. User callbacks are verified in [case 88](../fall88/README.md).

The 36 buffered sequences in `erwartet/RESULT.TXT` and the four sequences sent one key at a time in `erwartet/EINZEL.TXT` come from CA-Clipper 5.3 Intl. Each line contains the return value, cursor position, `LASTKEY()`, cursor shape, and 70 VGA cells with character and color data. Exit status 7 confirms that the test program reached the end. Both logs also show when Clipper redraws the visible window during buffered input.

Run this from the repository root.

```sh
python3 referenz/programm.py fall87
python3 referenz/programm.py --dos fall87
python3 referenz/fall87.py
python3 referenz/fall87.py --dos
```

To repeat the individual-key test in the Clipper text panel, copy `CHECK.PRG` and `plypper.project.json` into a working directory, create an empty `LIVE.TXT`, open the directory in the IDE, and press Ctrl+F9. After each result, press Enter to move to the next sequence.

| Sequence | Keys | Return value |
| --- | --- | ---: |
| Skip locked | Down, Down, Enter | 4 |
| Page and select | Page Down, Page Down, Down, Enter | 11 |
| End and abort | End, Up, Esc | 0 |
| Window controls | Ctrl+Home, Ctrl+End, Ctrl+Page Up, Ctrl+Page Down, Enter | 17 |

All four sequences in the Windows Theia IDE matched CA-Clipper in return value, cursor, and VGA cells. The IDE reported exit status 7.
