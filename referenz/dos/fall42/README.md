# Case 42 — Calendar names

[Deutsch](README.de.md)

`NTOCDOW()` returns the English weekday name for Sunday = 1 through Saturday = 7. `NTOCMONTH()` returns the English month name for January = 1 through December = 12. Numeric arguments are truncated to an unsigned 16-bit value. Out-of-range values and invalid arguments return an empty string.

The 36 output lines come from CA-Clipper Tools 3.0 US/Canada with its English name tables. [Historical NTOCDOW manual](https://harbour.github.io/ng/tools1-3/ngaa1d8.html) · [Historical calendar functions manual](https://harbour.github.io/ng/tools1-3/nga5aad.html)

```sh
python referenz/programm.py --dos fall42
```
