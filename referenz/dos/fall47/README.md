# Case 47 — File tools

[Deutsch](README.de.md)

A program creates test files, finds them with wildcards, reads their metadata, and copies, appends, and moves their contents. Verification compares 54 output lines with CA-Clipper 5.3 Intl. and CA-Clipper Tools 3.0 US/Canada. It checks return values and file contents after successful operations, when the source is missing, and when the destination already exists.

`FILENAME()` returns the last name found. A direct call to `FILEATTR()`, `FILESIZE()`, `FILEDATE()`, or `FILETIME()` starts a new search and replaces the search state. The test compares dates and times as relationships so runs remain comparable regardless of when they are performed.

Case 47 checks operation on a single volume. [Case 53](../fall53/README.md) adds copy timestamps and resuming a backup after a volume fills up. [CA-Clipper Tools 3 manual](https://harbour.github.io/doc/clct3.html)

```sh
python3 referenz/programm.py fall47
python3 referenz/programm.py --dos fall47
```
