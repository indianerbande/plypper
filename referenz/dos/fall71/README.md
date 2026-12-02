# Case 71 — DBF and field information

[Deutsch](README.de.md)

The case checks file sizes before and after `COMMIT`, field numbers, and type codes. It looks up field information at valid positions and at position zero. It also checks that reference arguments are identified correctly.

A fresh DOS run uses CA-Clipper 5.3 Intl. and the locally patched CA-Clipper Tools 3.0b library.

```sh
python3 referenz/programm.py fall71
python3 referenz/programm.py --dos fall71
```
