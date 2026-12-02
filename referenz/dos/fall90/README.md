# Case 90 — DBEDIT() callback

[Deutsch](README.de.md)

The sixth argument to `DBEDIT()` names the user callback. It receives the mode and the one-based column number. For unhandled keys, `LASTKEY()` gives the key code. The constants are in `DBEDIT.CH`.

| Mode | Observed in the reference run |
| --- | --- |
| `DE_IDLE` (0) | On entry, after navigation, or after refreshing when the key buffer is empty. |
| `DE_HITTOP` (1) | Up at the first visible record when the buffer is then empty. |
| `DE_HITBOTTOM` (2) | Down at the last visible record when the buffer is then empty. |
| `DE_EMPTY` (3) | Idle with an empty DBF. Buffered keys are processed first. |
| `DE_EXCEPT` (4) | Unhandled keys, including Enter and Esc. |

`DE_ABORT` (0) exits `DBEDIT()` with `.T.`. `DE_CONT` (1) resumes navigation. `DE_REFRESH` (2) reloads the visible data and reports the current idle mode again if the buffer is empty. A jump in the callback such as `GO 9` repositions the displayed region to the new record when navigation resumes. With `DE_ABORT`, the old region stays visible even if the callback moved the record pointer. In the reference run, `NIL`, `9`, `0.8`, and `1.8` also kept the menu running.

The 26 buffered cases with 43 callbacks and three individual-key sequences with 15 callbacks come from CA-Clipper 5.3 Intl. The log records mode, column, key code, record position, cursor, color attribute, and `BOF()`/`EOF()`. The test compares 222 VGA cells on each return. The buffered comparison also checks both DBFs' field definitions and contents, including modified and appended records.

```sh
python3 referenz/programm.py fall90
python3 referenz/programm.py --dos fall90
python3 referenz/fall90.py
python3 referenz/fall90.py --dos
```

For the text panel test, copy `CHECK.PRG` and `plypper.project.json` into a working directory, create an empty `LIVE.TXT`, open the directory in Theia, and press Ctrl+F9. After each result, press Enter to continue.

| Sequence | Input | Observation |
| --- | --- | --- |
| Choose column | Down, Right, Enter | Record 2, column 2 in the callback |
| Refresh stock | Right, Right, r, Down, Esc | Stock of 99.5 is visible after refresh, and cancellation leaves record 4 selected |
| Fill empty | r, Enter | The empty DBF now contains the visible `NEW` record |

All three sequences in the Windows Theia text panel match CA-Clipper for the callback log, result file, and VGA cells. The new stock value and the appended record remain in the DBF files after program exit.
