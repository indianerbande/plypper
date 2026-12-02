# Case 83 — Text menus and key prompts

[Deutsch](README.de.md)

`@ … PROMPT` displays menu items in the text window. The `MENU TO` test checks the initial selection, arrow keys, Home and End, selection with Enter, Page keys and initial letters, and cancellation with Esc. The log records `SET WRAP`, the target value, visible VGA attributes, the cursor position after the menu, and other details. The test also checks cursor positioning with `@ Row, Column` and `WAIT` with its default prompt and an output variable.

All 21 output lines, compiler diagnostics, and program exit status match CA-Clipper 5.3 Intl. in DOSBox-X.

```sh
python3 referenz/programm.py fall83
python3 referenz/programm.py --dos fall83
```
