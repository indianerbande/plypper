# Case 52 — DBFNTX errors and retries

[Deutsch](README.de.md)

The program checks table and index open errors, empty work areas, invalid field numbers, and inappropriate field values. It compares error objects, including file names, DOS error codes, subsystems, and permitted actions. A rejected field access leaves the record unchanged.

An error block lets two operations take their default action. In another case, the error block makes a missing DBF available. Clipper and Plypper then retry and report the same open alias.

```sh
python3 referenz/programm.py fall52
python3 referenz/programm.py --dos fall52
```
