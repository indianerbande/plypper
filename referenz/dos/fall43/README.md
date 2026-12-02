# Case 43 — Binary conversion

[Deutsch](README.de.md)

`FTOC()` writes a number as eight IEEE 754 bytes in little-endian order. `CTOF()` reads the first eight bytes of such a string as a finite number. Shorter strings yield zero. The test checks both directions, including signed zero and a bit pattern that survives the round trip unchanged.

The `XTOC()` comparison exercised numbers, strings, logical values, dates, `NIL`, and arrays. Dates are formatted as ANSI `YYYYMMDD`. An empty date yields eight spaces. The 31 output lines come from CA-Clipper Tools 3.0 US/Canada. [Historical conversion functions manual](https://harbour.github.io/doc/clct3.html)

```sh
python referenz/programm.py --dos fall43
```
