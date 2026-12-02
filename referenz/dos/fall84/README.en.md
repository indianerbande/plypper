# Case 84 — Class(y) READONLY fields

[Deutsch](README.md)

`VAR … READONLY`, `VAR … RO`, and `CLASS VAR … READONLY` restrict writes. The reference run checks multiple names in one declaration, simple and compound assignments, and reads and writes from the declaring class, a subclass, and external code.

The Class(y) 2.4b library allows writes to exported `READONLY` fields from the declaring class and subclasses. Only the declaring class can write protected fields. The run also captures the error when the declaring class writes a hidden `RO` field. If the error block returns, the field stays unchanged and the assignment yields `NIL`.

All 20 output lines, compiler diagnostics, and program status match CA-Clipper 5.3 Intl., Class(y) 2.4b, and Blinker 6. See [case 60](../fall60/README.en.md) for setup.

```sh
python3 referenz/programm.py fall84
python3 referenz/programm.py --dos fall84
```
