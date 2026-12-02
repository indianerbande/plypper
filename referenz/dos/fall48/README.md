# Case 48 — Directories and file metadata

[Deutsch](README.de.md)

The program creates a directory, enters it, returns, and removes it. It checks DOS file names and error codes for missing paths and for attempts to remove the current directory or a nonempty directory. An open NTX index remains active after the working directory changes. The update can be found after reopening the index in its original directory.

`SETFDATI()` and `FILEDATE()`/`FILETIME()` check leap years, omitted and invalid values, and DOS's two-second timestamp resolution. `SETFATTR()` checks archive and read-only attributes. On Windows, Plypper uses native file attributes. POSIX supports read-only mode for regular files and directories. The other settable DOS attributes use the Windows mapping.

A fresh reference run uses CA-Clipper 5.3 Intl. and Tools 3.0 US/Canada on a FAT12 image generated for the run, so DOSBox-X stores explicitly set timestamps. [DOSBox-X image documentation](https://dosbox-x.com/wiki/Guide%3AManaging-image-files-in-DOSBox%E2%80%90X)

```sh
python3 referenz/programm.py fall48
python3 referenz/programm.py --dos fall48
```
