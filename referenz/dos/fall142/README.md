# Case 142 — CT.CH keyboard compatibility

[Deutsch](README.de.md)

Including CT.CH records the procedure name associated with `SET KEY … TO` for `CSETKEY()`. Clearing the binding clears the name. The header's `SAVESETKEY()` and `RESTSETKEY()` also preserve these names. Their array includes the packed key codes, the code blocks and an opaque character string for the procedure table.

The header activates Summer ’87 encoding for the executable. `KEYREAD()` represents an ASCII character as character/zero and an extended key as scan/one. The case checks both with BIOS input. `SET TYPEAHEAD TO` clears the Tools history. The reference also compares `INKEYTRAP()` before and after the first ordinary `INKEY()`, including the caller, line and variable passed to a bound procedure.

```sh
python3 referenz/programm.py fall142
python3 referenz/programm.py --dos fall142
```
