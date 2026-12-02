# Case 04 — TBrowse

[Deutsch](README.de.md)

[BROWSE.PRG](BROWSE.PRG) uses `TBrowseDB()` and two `TBColumnNew()` columns for `CODE` and `PAYLOAD`. The program opens the table from the [DOS file pair in case 02](../fall02/erwartet) in read-only mode with the NTX index active. The browse displays five data rows. The arrow keys move the selection, and Page Up and Page Down scroll a page. Home jumps to the start of the table and End to its end. Enter selects the current physical record. Escape exits without a selection. [CA-Clipper 5.3 TBrowse reference](https://harbour.github.io/ng/c53g01c/ng15a315.html)

| Sequence | Observation in Clipper and Plypper |
| --- | --- |
| Selection | Two steps down pass the second `ALFA` entry and reach `ALFAZ`. Right and Left switch columns. Enter selects record 5 with payload 104. |
| Scrolling | Leaving the fifth visible row scrolls the window. After six steps down and one up, the selected value is `ITEM02` in record 43. |
| Pages | Page Down and Page Up move the window by five rows and keep the cursor on the same screen row when possible. The run selects `ITEM03` in record 42. |
| Start page | Page Up scrolls to the first window and preserves the cursor row. The run selects `ITEM01` in record 44. |
| End page | The last window starts at `ITEM36` and ends at `ÄRGER`. Paging back preserves the cursor row. The selected value is `ITEM34` in record 11. |
| Boundaries | Navigating past the start or end sets `HitTop` or `HitBottom`. Home and End take the window to the respective boundary. Escape writes `cancel`. |
| End of the table | End displays `ÄRGER` on the last visible row. One step up and Enter select `ZEBRA` in record 1. |

## Verification

Run this from the repository root.

```sh
python3 referenz/fall04.py
```

The test compiles the same source with Clipper and Plypper. Both receive copies of the DBF and NTX from case 02 and key sequences from [tasten.json](tasten.json). DOS receives keys through the BIOS buffer and Plypper reads them from standard input with `INKEY(0)`. On November 21, 2026, all seven logs matched byte for byte. After each navigation step the test compares the record, visible characters, cursor position, color attribute of the selected cell, and both boundary flags. It also checks the files after reading. [DOS recordings](erwartet)

## Run interactively

Run this in a macOS or Linux terminal from the repository root.

```sh
projekt="$PWD"
lauf=$(mktemp -d)
cp referenz/dos/fall02/erwartet/ITEMS.DBF referenz/dos/fall02/erwartet/ITEMS.NTX "$lauf/"
python3 -m plypper compile -o "$lauf/BROWSE.ply" referenz/dos/fall04/BROWSE.PRG
(cd "$lauf" && PYTHONPATH="$projekt" python3 -m plypper run BROWSE.ply)
```

The current cell appears in inverse video. The run records the selection or cancellation in `RESULT.TXT` in its working directory.
