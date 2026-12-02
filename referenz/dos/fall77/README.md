# Case 77 — SET queries

[Deutsch](README.de.md)

The test compares date format codes, decimal places, the default directory, and the search path with the current Clipper settings. For code block bindings, `CSETKEY()` returns an empty string in the tested profile.

A fresh DOS run uses CA-Clipper 5.3 Intl. and the locally patched CA-Clipper Tools 3.0b library.

```sh
python3 referenz/programm.py fall77
python3 referenz/programm.py --dos fall77
```
