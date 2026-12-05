# Case 236 · CLIPPER.LIB · Custom CDX orders

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test switches a CDX tag to custom mode and checks manual key deletion and insertion with `DBOI_KEYDELETE` and `DBOI_KEYADD`. The tested DOS driver derives the key from the current record. The test checks appending, reopening, `PACK`, `REINDEX` and switching the custom flag again.

The reader checks the stored custom flag, key values and record numbers with files from both runtimes. Run `python3 referenz/programm.py fall236` against the recorded DOS files. With `--dos`, DOS and Plypper also read the fresh files from one another.
