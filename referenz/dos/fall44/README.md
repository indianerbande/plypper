# Case 44 — Calendar names and date text

[Deutsch](README.de.md)

`CTODOW()` and `CTOMONTH()` look up English names without regard to case. If a prefix is ambiguous, the library returns the highest matching number. For example, `CToMonth("J")` selects July and `CToDoW("T")` selects Thursday.

`DMY()` and `MDY()` format an explicitly supplied date with the full month name. `SET CENTURY` determines the year width. `DMY()` can put a period after the day. An empty date yields an empty string. Some original calls without a valid date returned bytes from the runtime environment. Verification of these two functions is limited to date arguments.

This case links the real-mode library for Clipper 5.3 from CA-Clipper Tools 3.0b. The original 3.0 library returned incorrect results for these functions when used with Clipper 5.3. [Installing the 3.0b reference library](../README.md#tools-30b-for-clipper-53)

```sh
python referenz/programm.py fall44
python referenz/programm.py --dos fall44
```
