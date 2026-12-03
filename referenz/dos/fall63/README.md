# Case 63 — Class(y) class variables with SHARED

[Deutsch](README.de.md)

The starting point is a class with a regular class variable and a variable declared with `SHARED`. Both classes start with `NIL`. The program writes through the base class, the subclass, and an instance's class object. Regular class variables stay separate.

With Clipper 5.3 Intl., Class(y) 2.4b, and Blinker 6 in real mode, reading the shared variable still returns `NIL` after an assignment. Newly compiled Plypper bytecode uses the same expected output, `RESULT.TXT`. Programs already compiled as bytecode version 4 retain the shared stored value.

```sh
python3 referenz/programm.py fall63
python3 referenz/programm.py --dos fall63
```
