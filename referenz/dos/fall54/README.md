# Case 54 — File creation and overwrite protection

[Deutsch](README.de.md)

The program checks `CSETSAFETY()` and its effect on copying, appending, and writing with `STRFILE()`. It checks writing at an offset, appending, truncating, DOS file attributes at creation, and deleting a file or multiple wildcard matches.

All 46 output lines match CA-Clipper 5.3 Intl. with the library from the Clipper Tools 3.0b patch. On FAT, a region skipped by writing at an offset may expose previous sector data in the original. Plypper fills it with null bytes. The reference case compares lengths and the bytes explicitly written.

```sh
python3 referenz/programm.py fall54
python3 referenz/programm.py --dos fall54
```
