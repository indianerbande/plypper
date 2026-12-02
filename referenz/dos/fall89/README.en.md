# Case 89 — Record selection with DBEDIT()

[Deutsch](README.md)

The project creates a table with 18 items and an empty DBF. Items have character, numeric, logical, and date fields. The test sequences use both physical record order and an NTX index. With the index active, the sequences hide deleted records and filter out items with fewer than six units in stock.

CA-Clipper 5.3 Intl. returns `.T.` for both Enter and Esc in this profile and leaves the record pointer at the last visible record selected. `LASTKEY()` distinguishes selection from cancellation. Verification covers changing rows and columns, Page keys, Home and End, Ctrl navigation, horizontal scrolling in a narrow window, and partial pages at the table boundaries. It also covers an empty table, a filter with no matches, and a column expression with custom headings and separators. With no open table, Clipper reports `DBCMD/2001` for `DBGOBOTTOM`.

The logs compare the return value, record number and item code, key code, cursor, `BOF()`/`EOF()`, and characters and color attributes in the displayed region. With buffered keys the test also compares DBF field definitions and stored records. It covers 36 buffered test lines and three sequences sent one key at a time.

```sh
python3 referenz/programm.py fall89
python3 referenz/programm.py --dos fall89
python3 referenz/fall89.py
python3 referenz/fall89.py --dos
```

For the Clipper text panel test, copy `CHECK.PRG` and `plypper.project.json` into a working directory, create an empty `LIVE.TXT`, open the directory in Theia, and press Ctrl+F9. After each result, press Enter to continue.

| Sequence | Keys | Record after return |
| --- | --- | --- |
| Choose stock | Down, Down, Right, Page Down, Enter | 7 (`K12`) |
| Cancel index | Page Down, Down, Esc | 12 (`K 7`) |
| Other columns | Right, Ctrl+Right, Ctrl+Right, Right, Enter | 12 (`K 7`) |

All three individual-key sequences in the Windows Theia text panel matched CA-Clipper, including the VGA cells and result file. The test program exited with the expected status 7.

The callback is verified in [case 90](../fall90/README.en.md). Picture formats, headers, footers, and separators are verified in [case 91](../fall91/README.en.md).
