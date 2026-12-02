# Case 68 — Separate CDX files

[Deutsch](README.de.md)

Clipper and Plypper create a second CDX file alongside the structural CDX. The program compares tags when opening the files, checks the active order after `SET INDEX TO` and `USE … INDEX`, and verifies key changes in both files.

A fresh comparison uses CA-Clipper 5.3 Intl. and its supplied driver libraries. It checks diagnostics, exit status, and file output after interchange.

```sh
python3 referenz/programm.py fall68
python3 referenz/programm.py --dos fall68
```
