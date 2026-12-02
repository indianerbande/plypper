# Case 39 — Descending NTX indexes

[Deutsch](README.de.md)

`CHECK.PRG` creates a DBF with 30 records and three NTX files covering descending character and numeric keys and `UNIQUE`. Long character keys span several index pages. `SEEK "MID"` first finds `MIDWEST`. A key padded to field width matches the first exact duplicate. Further searches check hard misses, `SOFTSEEK` at both boundaries, and negative numeric keys.

`READ.PRG` changes keys, adds a record, and checks the order after `COMMIT`, reopening, and `REINDEX`. When a key changes, the record first goes to the end of the group of equal keys. When rebuilding the index, Clipper orders that group by record number. The original run produces NTX signature `0x0007` with the descending-key flag set.

The reference runner compares result files, DBF records, compiler diagnostics, and program exit status. With `--dos` it runs both programs with CA-Clipper 5.3 Intl. in DOSBox-X and has Clipper and Plypper open and update each other's files.

```sh
python referenz/programm.py fall39
python referenz/programm.py --dos fall39
```
