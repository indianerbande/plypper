# Case 96 — Listing files with DIRECTORY()

[Deutsch](README.de.md)

The run checks the five columns from `DIRECTRY.CH`, timestamps against `FileDate()` and `FileTime()`, the read-only attribute, requested directory entries, and matching patterns for exact names, `?`, `*`, and files without extensions. `DIRECTORY()` runs between `FileSeek()` and `FileSize()` so a change to the active Tools file search state would be apparent. All 14 output lines match CA-Clipper 5.3.

```sh
python3 referenz/programm.py --dos fall96
```
