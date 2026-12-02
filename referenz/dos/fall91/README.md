# Case 91 — DBEDIT() column formats

[Deutsch](README.de.md)

The item table contains character fields, prices, and logical values. The reference run checks picture masks for signs, decimal separators, and zero values, plus date formats, multiline headings and footers, and shared and per-column separators. A second table checks the `<Memo>` placeholder for populated and empty memo fields.

The 14 buffered sequences compare the return value, record, key code, cursor, and 324 VGA cells each against CA-Clipper 5.3 Intl. The test also compares the item table's field definitions and records.

```sh
python3 referenz/programm.py --dos fall91
python3 referenz/fall91.py --dos
```

For the text panel test, copy `CHECK.PRG` and `plypper.project.json` into a working directory, create an empty `LIVE.TXT`, open the directory in Theia, and press Ctrl+F9. After each result, press Enter to continue.

| Sequence | Input | Record after return |
| --- | --- | --- |
| Mixed | Down, Right, Enter | 2 |
| Shared | Page Down, Esc | 4 |

Both sequences produce the same result files and VGA cells as CA-Clipper in the CLI and the Windows Theia text panel.
