# Case 98 — DBF transfers between DBFNTX and DBFCDX

[Deutsch](README.de.md)

The program converts text memos between DBT and FPT during export and import. One memo is 601 characters long and ends with a CP437 character. The read comparison opens files from both runtimes and also checks the structural CDX index. A self-import limited by `NEXT 1` runs on a table opened in shared mode.

The error cases compare CA-Clipper error objects for a missing source, an open destination, different types for fields of the same name, and a missing work area. A table without any matching fields yields a new blank record.

```sh
python referenz/programm.py fall98
python referenz/programm.py --dos fall98
```
