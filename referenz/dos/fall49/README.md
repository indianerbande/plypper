# Case 49 — Error objects and replacement values

[Deutsch](README.de.md)

The original program collects 37 results from an error block and `RECOVER`. Cases cover invalid arguments to arithmetic, comparison, and logical operators, division and remainder by zero, array read and write errors, and selected runtime functions. The comparison checks the operation name, error text, subsystem, general code and subcode, severity, permitted actions, and error arguments.

Verification also checks rounding of a fractional array index, return values of short-circuit operators, and resuming evaluation with a replacement value from `ERRORBLOCK()`. [CA-Clipper 5.3 reference](https://harbour.github.io/doc/clc53.html)

```sh
python3 referenz/programm.py fall49
python3 referenz/programm.py --dos fall49
```
