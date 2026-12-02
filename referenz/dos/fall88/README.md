# Case 88 — ACHOICE() callback

[Deutsch](README.de.md)

The seventh argument names a user callback. It receives the mode, one-based list position, and zero-based window row. `LASTKEY()` reports the key code. The constants are in `ACHOICE.CH`.

| Mode | Observed in the reference run |
| --- | --- |
| `AC_IDLE` (0) | After navigation when the key buffer is empty. The first idle callback happens after the first key. |
| `AC_HITTOP` (1) | Up at the first selectable entry. |
| `AC_HITBOTTOM` (2) | Down at the last selectable entry. |
| `AC_EXCEPT` (3) | Includes letters, Enter, Esc, Home, End, Left, and Right. |
| `AC_NOITEM` (4) | Once for a list with all entries disabled, or when redrawing disables the last selectable entry. An empty list ends without a callback. |

`AC_ABORT` (0) returns `0`, `AC_SELECT` (1) returns the current list position, `AC_CONT` (2) waits for more keys, and `AC_GOTO` (3) finds the next selectable entry with the typed initial. `AC_REDRAW` (4) reloads the entries and selection flags and redraws the list. In `AC_NOITEM`, the return value remains `0` even if the callback enables an entry and returns `AC_REDRAW`. In the tested case with an unrecognized return value, `9` let the menu continue, `NIL` ended it, and `1.8` selected the current entry.

The 23 buffered sequences record 38 calls. The three sequences sent one key at a time record 13 more. The log also records cursor position, the visible color during the callback, 48 VGA cells after each return, and program exit status. Expected results come from CA-Clipper 5.3 Intl.

```sh
python3 referenz/programm.py fall88
python3 referenz/programm.py --dos fall88
python3 referenz/fall88.py
python3 referenz/fall88.py --dos
```

For the Clipper text panel test, copy `CHECK.PRG` and `plypper.project.json` into a working directory, create an empty `LIVE.TXT`, open the directory in Theia, and press Ctrl+F9. After each result, press Enter to continue.

| Sequence | Keys | Return value |
| --- | --- | ---: |
| Navigation | Up, Down, a, a, Enter | 7 |
| Cancel | Page Down, Home, Esc | 0 |
| Redraw | r, Down, Enter | 2 |

All three Windows Theia IDE sequences matched CA-Clipper for the callback log, return value, cursor, and VGA cells. The IDE reported exit status 7, as expected by the test.
