# Case 45 — Clipper Tools packing formats

[Deutsch](README.md)

`CHARPACK()` writes run-length encoding with identifier `9E9E` and dictionary encoding with identifier `EEEE`. The case checks block boundaries at 255 and 256 bytes, NUL and FF, frequency overflows, and dictionaries with up to 255 distinct bytes. With 256 distinct bytes, the input is returned unchanged. Short dictionary cases show when Clipper returns the unchanged input and when the packed result is just as long or longer.

`CHARUNPACK()` reads both formats. The program compares the full unpacked contents of each packing test against the input. It also reads two predefined byte sequences and checks that unpacked data passes through unchanged. For longer results, the log reports the length and 24 bytes each from the beginning, middle, and end.

```sh
python3 referenz/programm.py fall45
python3 referenz/programm.py --dos fall45
```

A fresh DOS run uses unmodified CA-Clipper 5.3 Intl. with `CT53.LIB` from the Tools 3.0b patch. The test program generates the hex output itself. [DOS reference environment](../README.en.md#set-up-local-dos-tools)
