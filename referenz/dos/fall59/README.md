# Case 59 — Text effects and color inversion

[Deutsch](README.de.md)

`SAYDOWN()`, `SAYSPREAD()`, and `SAYMOVEIN()` write using the current standard color attribute. The program checks direction, default positions, different string lengths, and the cursor at the screen edges. `INVERTATTR()` and `INVERTWIN()` swap the color bits and preserve intensity and blinking.

All 36 output lines match CA-Clipper 5.3 Intl. and Tools 3.0 US/Canada. The program reads the output after each call. Timing and intermediate frames are outside the comparison.

```sh
python3 referenz/programm.py fall59
python3 referenz/programm.py --dos fall59
```
