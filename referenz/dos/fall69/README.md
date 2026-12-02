# Case 69 — Conditional CDX tags

[Deutsch](README.de.md)

The `FOR` clause checks a logical field and the deletion flag. Field changes, `DELETE`, and `RECALL` update tag membership. The stored condition remains in effect when the files are reopened and exchanged.

A fresh comparison uses CA-Clipper 5.3 Intl. and its supplied driver libraries. It checks diagnostics, exit status, and file output after interchange.

```sh
python3 referenz/programm.py fall69
python3 referenz/programm.py --dos fall69
```
