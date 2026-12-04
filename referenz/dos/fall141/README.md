# Case 141 — CT.CH, indexed tables and timers

[Deutsch](README.de.md)

The program opens an indexed table with `USE … INDEX …` and verifies the alias and record order. With `CSETRDONLY(.T.)`, writing to a field raises DBFNTX/1025 and preserves its value. The comparison also checks how the `CT.CH` form of `SETCURSOR()` resets the cursor shape.

`SETTIC(.T.)` restarts the accelerated timer. `GETTIC()` reads its count. The comparison checks for progress and restart using conditions so the processor speed does not affect the log. Calling `SETTIC()` without an argument stops the accelerated timer in the reference profile. The test captures the escape sequence written to standard output by `ISANSI()` and reads the `SHOWTIME()` clock directly from the screen cells.

```sh
python3 referenz/programm.py fall141
python3 referenz/programm.py --dos fall141
```
