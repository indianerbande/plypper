# Case 97 — DBF import and export with DBFNTX

[Deutsch](README.de.md)

The case creates a DBF with character, numeric, date, logical, and memo fields. `COPY TO` checks the controlling index order, filters, deletion marks, and the column order given by `FIELDS`. Output also records the record position after `FOR`, `WHILE`, `NEXT`, `RECORD`, and `REST`. When `RECORD` or `NEXT` starts on a hidden record, CA-Clipper includes that record.

`APPEND FROM` imports by field name into a DBF with a different layout. The test checks rounding in a narrower numeric field, preservation of additional fields, memos, and a lookup in the destination's already open index. The runner compares 87 output lines and the DBF field definitions and records.

```sh
python referenz/programm.py fall97
python referenz/programm.py --dos fall97
```
