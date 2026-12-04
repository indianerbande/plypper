# Case 145 — TPC database browsers, input masks and locking

[Deutsch](README.de.md)

The Clipper program creates its own DBF and runs the same operations on the installed DOS TPC.LIB and in Plypper. The 33 log entries cover the following behavior.

- `NETUSE(file, exclusive, seconds)` opens the file in the current work area. The case checks its default alias and the success values of `NETAPPEND`, `NETRLOCK` and `NETFLOCK`. Plypper uses the underlying DBF record and file locks. The Python tests additionally hold a lock from another runtime and check retry, timeout and record count.
- `XBROWSE` and `BROWSE` return NIL without an open table. With a table open, the case sends navigation, character-search and exit keys, checks the selected record, and compares the saved screen. The outer keyboard poll can consume Escape before a pending move takes effect.
- `LETTER1ST`, `JUMP2`, `SEARCH` and `SEARCHMORE` navigate the selected column or record. The test visits two matching records and retains the second after search exhaustion. `SHEET`, `STRUCTINFO`, `DATEIINFO` and `KEYHELP` restore the caller's screen. The case compares that restored screen and the text painted by `DBSTATUS`. The transient help text and each dialog's intermediate screen cells are outside the comparison.
- `CLEANUP` packs the table. `XAPPEND` invokes an application mask by name and marks the final rejected row deleted. The program supplies deterministic answers through its own `EINGABE` and `JANEIN` functions.
- `ADDFIELD` returns 2 for an incorrect argument count and 1 for a duplicate field. Opening a missing DBF raises DBFNTX error 1001. On success it returns 0, adds the field, copies the records and leaves the old DBF in a DBK backup. The test supplies an alphabetic `TEMPFILE()` name because the original TPC generator can produce a numeric temporary alias which Clipper rejects before copying the structure. Plypper builds the replacement directly. A Python test checks memo data, rows originally marked deleted, and the original DBF bytes in the backup.

```sh
python3 referenz/programm.py fall145
python3 referenz/programm.py --dos fall145
python3 -m unittest discover -s tests -p test_tpc_tables.py
```
