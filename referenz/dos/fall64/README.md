# Case 64 — Cursor, key bindings, and GET list

[Deutsch](README.de.md)

The program saves the cursor position and shape, two key bindings, and a dynamic GET list. After restoring them, `KEYBOARD` enters a string and a number. The two bound keys invoke their stored code block. Afterward, the text is `XYC` and the number is `42`.

All 32 output lines match CA-Clipper 5.3 Intl. and Tools 3.0b.

```sh
python3 referenz/programm.py fall64
python3 referenz/programm.py --dos fall64
```
