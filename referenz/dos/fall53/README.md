# Case 53 — File checksums and copy state

[Deutsch](README.de.md)

The FAT12 run compares `FILECHECK()` and `CHECKSUM()` on empty and binary data, small and large files, and a wildcard. The test over 64 KiB also checks overflow of the file checksum's length field. The copy functions check timestamp preservation and when a copy is considered complete.

In a separate measurement with the original, `FILECOPY(..., .T.)` filled a 160 KiB disk with 160,256 bytes. `FILECCONT()` wrote the remaining 31,744 bytes to the second volume. The additional Python test simulates the measured capacity limit and compares both complete file segments with the input. The amount of disk space in use on the host does not affect it.

```sh
python3 referenz/programm.py fall53
python3 referenz/programm.py --dos fall53
python3 -m unittest discover -s tests -p test_tools_copy.py
```
