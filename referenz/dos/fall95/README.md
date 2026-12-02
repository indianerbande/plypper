# Case 95 — Copying a DBF structure

[Deutsch](README.de.md)

The source table contains a record with a memo. The run checks `DBSTRUCT()`, copying an empty structure, and replacing a populated destination DBF. `FIELDS` can appear before or after `TO`. The selected field order is preserved and an unknown field name in an otherwise valid selection is skipped. Destinations are passed as both literals and expressions. The comparison covers the 23 output lines as well as fields and records in all five DBFs.

```sh
python3 referenz/programm.py --dos fall95
```
