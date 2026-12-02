# Case 92 — Editing text and memos with MEMOEDIT()

[Deutsch](README.de.md)

The test program opens text from a DBF memo, saves one change, and discards another. It reopens the DBF and checks the stored value.

The 42 buffered sequences compare return values, key codes, the cursor, and 66 VGA cells each with CA-Clipper 5.3 Intl. They cover reading and display modes, hard and soft line breaks, tabs, inserting and overwriting, delete commands, and starting positions. The user callback logs `ME_INIT`, `ME_IDLE`, `ME_UNKEY`, and `ME_UNKEYX` with their positions. The sequence with an insert indicator also compares 20 VGA cells in the status line.

```sh
python3 referenz/programm.py --dos fall92
python3 referenz/fall92.py --dos
```

For the text panel test, copy `CHECK.PRG` and `plypper.project.json` into a working directory, create an empty `LIVE.TXT`, open the directory in Theia, and press Ctrl+F9. After each result, press Enter to continue.

| Sequence | Input | Result |
| --- | --- | --- |
| Save memo | End, !, Ctrl+W | Saves `First note!`. |
| Discard memo | X, Esc | Preserves the last saved text. |
| Browse memo | Down, Down, X, Esc | Shows the last three lines. |
| Callback memo | Alt+M, F1, X, F1, Ctrl+W | Ignores Alt+M. The F1 callbacks move by a word, then to the end of the window. |

All four sequences in the CLI and the Windows Theia text panel produce the same callback logs, result files, and VGA cells as CA-Clipper.
