# Case 149 · OOP.LIB paths and type conversions

[Deutsch](README.de.md)

The test compares 335 output lines, compiler diagnostics and the exit status against CA-Clipper. The Blinker map assigns all five functions to the `OOP` module. Both `DelExtension()` and `DelExtensi()` call the same export. [Test program](CHECK.PRG) · [DOS output in CP437](erwartet/RESULT.TXT)

| Function | DOS library behavior |
| --- | --- |
| `DelPath(c)` | Returns the text after the last backslash. A drive-relative name such as `C:stock.dbf` keeps the drive prefix. A trailing backslash yields an empty string. |
| `DelExtension(c)` | Removes the last dot and everything following it. Thus `a.b\stock` becomes `a`, and `a.b.c` becomes `a.b`. |
| `DelLastDir(@c)` | With two or more backslashes, returns the prefix through the penultimate backslash. A single backslash preserves the entire path. Zero backslashes yield an empty string. A character variable passed by reference receives the result. |
| `Cvt2Char(x)` | Preserves spaces in text, uses Clipper numeric width and decimal places for numbers, and uses the selected date format for dates. Logical values produce `YES` or `NO`, arrays `{ARRAY!}`, blocks `{CODEBLOCK!}`, objects `{OBJECT!}`, and `NIL` an empty string. |
| `Cvt2Num(x)` | Reads the numeric prefix of text and DBF memos using `VAL()` rules. Numbers retain their value, `.T.` gives 1, and all other tested types give 0. |

The case also covers CP437 names, UNC paths, forward slashes, missing arguments, and error handlers that break or return a substitute. Reading a DBF memo field directly produces type `M`. Passing it to `DelLastDir()` returns its contents as text, including any backslashes. The test records the arguments and results separately.

Run `python3 referenz/programm.py fall149` to compare against the recorded results. For a fresh DOS run, configure `OOP_ROOT` as in case 148 and run `python3 referenz/programm.py --dos fall149`. [Reference environment](../fall148/README.md)
