# Case 93 — Visible GET LISTBOX

[Deutsch](README.de.md)

The reference run uses CA-Clipper 5.3 Intl. and links `LLIBG.LIB` for the list control. It compares the bound values, `UPDATED()`, `LASTKEY()`, the cursor position, and 65 VGA cells each before, during, and after `READ`. The list scrolls vertically when needed. F1 logs the focus state without leaving the form.

```sh
python3 referenz/programm.py --dos fall93
python3 referenz/fall93.py --dos
```

| Sequence | Behavior in CA-Clipper and Plypper |
| --- | --- |
| Down and Up arrows | Move the selection, and the visible region follows it. |
| Initial letter | Repeated keystrokes cycle through matching entries and wrap from the end back to the start. |
| Enter | Accepts the selection. `VALID` may prevent leaving the field. |
| Esc | Accepts the selection. It skips `VALID` and leaves `UPDATED()` at its previous value. |
| Tab | Focus moves to the next GET if its `WHEN` condition allows it. |
| Page Up, Page Down, Ctrl+End | End `READ` after successful validation. |

Besides numeric positions, the run checks character values with and without distinct display text, an empty list that raises error 1132, truncated text and captions, color attributes, a skipped field, rejected validation, and switching to a text field. The [CA-Clipper reference entry](https://www.itlnet.net/programming/program/reference/c53g01c/ngb388e.html) describes additional options in the original.

For the three individual-key sequences, Plypper uses the same project file in the CLI and with the text panel protocol. To reproduce them manually in the IDE, copy `CHECK.PRG` and `plypper.project.json` into a working directory, create an empty `LIVE.TXT` there, and start with Ctrl+F9.

| Sequence | Input |
| --- | --- |
| Scroll | F1, Down, F1, Down, F1, Enter |
| Esc | Down, Esc |
| Switch fields | Down, Tab, Z, Enter |

After each sequence, press Enter to move to the next case.
