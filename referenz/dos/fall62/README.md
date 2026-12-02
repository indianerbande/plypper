# Case 62 — Class(y) multiple inheritance

[Deutsch](README.de.md)

A class inherits from two base classes that share a common ancestor. The program checks the lookup order for methods of the same name, `Super`, explicitly naming a base class, and an instance field updated by both inheritance branches.

All 15 output lines match CA-Clipper 5.3 Intl., Class(y) 2.4b, and Blinker 6 in real mode. Set up the environment as for [case 60](../fall60/README.md).

```sh
python3 referenz/programm.py fall62
python3 referenz/programm.py --dos fall62
```
