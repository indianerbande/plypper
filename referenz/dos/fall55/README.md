# Case 55 — Trigonometry and precision

[Deutsch](README.de.md)

The case checks `ACOT()`, `ATN2()` on the axes and in several quadrants, and trigonometric calculations and conversions. All 79 output lines match Clipper 5.3 and Tools 3.0 US/Canada with the default format and with an explicit 12 decimal places.

In this version, `SETPREC()` changes the value reported by `GETPREC()`. The tested calculations return the same values across precision settings. `SET DECIMALS` sets the default format for newly computed results. Stored results retain their decimal precision. [Clipper Tools 3 documentation](https://harbour.github.io/doc/clct3.html)

```sh
python3 referenz/programm.py fall55
python3 referenz/programm.py --dos fall55
```
