# Case 56 — Search state and strings

[Deutsch](README.de.md)

This program saves and restores active token and file searches. It checks the delimiters immediately surrounding the result of `TOKEN()` and uses `STRSWAP()` with one and two reference arguments. All 42 output lines match CA-Clipper 5.3 Intl. and Tools 3.0 US/Canada as long as the host file system uses the same search order. `FILESEEK()` follows the host's enumeration order. File names and metadata can therefore differ on another file system.

`SAVETOKEN()` returns 15 bytes and `SAVEFSEEK()` returns 45 bytes. The snapshots hold runtime-specific data in Clipper. Plypper uses its own opaque values of the same length and restores them within the same run. Restoring a file search resumes the same DOS search cursor. If the cursor has already advanced, restoring it again resumes at its current position.

```sh
python3 referenz/programm.py fall56
python3 referenz/programm.py --dos fall56
```
