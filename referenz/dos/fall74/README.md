# Case 74 — Temporary files and paths

[Deutsch](README.de.md)

The program verifies that temporary files are empty and can be deleted. It checks file extensions, invalid directories, and canonical paths. The comparison checks only properties of drive letters and randomly generated file names.

A fresh DOS run uses CA-Clipper 5.3 Intl. and the locally patched CA-Clipper Tools 3.0b library.

```sh
python3 referenz/programm.py fall74
python3 referenz/programm.py --dos fall74
```
