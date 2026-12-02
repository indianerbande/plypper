# Case 67 — CDX key types and uniqueness

[Deutsch](README.de.md)

The program checks a composite expression with `UPPER()`, date and logical fields, negative decimal values, uniqueness, and the order of equal keys in a descending tag. Both runtimes also search files written by the other implementation.

A fresh comparison uses CA-Clipper 5.3 Intl. and its supplied driver libraries. It checks diagnostics, exit status, and file output after interchange.

```sh
python3 referenz/programm.py fall67
python3 referenz/programm.py --dos fall67
```
