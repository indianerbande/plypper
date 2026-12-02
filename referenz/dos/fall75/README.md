# Case 75 — Keyboard buffer

[Deutsch](README.de.md)

The case checks packed key codes, appending, buffer size, and cursor state. In the verified DOS profile without an enhanced driver, `KEYREAD()` returns an empty string for the injected keys.

A fresh DOS run uses CA-Clipper 5.3 Intl. and the locally patched CA-Clipper Tools 3.0b library.

```sh
python3 referenz/programm.py fall75
python3 referenz/programm.py --dos fall75
```
