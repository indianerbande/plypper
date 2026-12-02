# Case 50 — Default directory and search paths

[Deutsch](README.de.md)

The program creates tables in several directories and checks the search order from `SET DEFAULT` and `SET PATH`. The default directory also determines where new DBF and NTX files are created. An explicit path bypasses the search. After a directory change, relative defaults and search paths are resolved from the new working directory.

Verification checks `FILE()` and the different lookup behavior of `FOPEN()` and `FILESIZE()`. It covers dynamic and literal paths, multiple directories, `SET()` and its return values, and clearing the options. All 36 result lines, diagnostics, and exit status match CA-Clipper 5.3 Intl. [CA-Clipper 5.3 reference](https://harbour.github.io/doc/clc53.html)

```sh
python3 referenz/programm.py fall50
python3 referenz/programm.py --dos fall50
```
