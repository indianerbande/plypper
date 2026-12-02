# Case 61 — Class(y) class variables

[Deutsch](README.de.md)

Instances read and write class variables through `:Class`. The program checks that `InitClass()` is called once, that class methods can be inherited, and that base classes and subclasses have separate class variable values.

All 13 output lines match CA-Clipper 5.3 Intl., Class(y) 2.4b, and Blinker 6 in real mode. Set up the environment as for [case 60](../fall60/README.md).

```sh
python3 referenz/programm.py fall61
python3 referenz/programm.py --dos fall61
```
