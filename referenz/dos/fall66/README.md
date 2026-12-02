# Case 66 — DBFCDX with FPT and multi-page tags

[Deutsch](README.de.md)

The 243 records occupy several CDX leaves. Three tags check character keys and ascending and descending numeric keys. After a switch between runtimes, the memo grows to 800 characters. The second run reopens the DBF, CDX, and FPT files and checks values and search results.

A fresh comparison uses CA-Clipper 5.3 Intl. and its supplied driver libraries. It checks diagnostics, exit status, and file output after interchange.

```sh
python3 referenz/programm.py fall66
python3 referenz/programm.py --dos fall66
```
