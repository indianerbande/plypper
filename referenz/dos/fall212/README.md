# Case 212 · DBFMDX · Updates, tag maintenance, and memos

[Deutsch](README.de.md) · [DBFMDX reference](../../../docs/referenz/dbfmdx.md)

The test opens the DOS files from case 211 in shared mode. The comparison checks key changes, appends, updates to conditional tags, logical deletion, and the complete record orders after `REINDEX` and `PACK`. In a fresh DOS run, CA-Clipper reopens the files updated by Plypper.

- [TAGOPS.PRG](TAGOPS.PRG) deletes production tags and reopens the empty MDX.
- [DETACH.PRG](DETACH.PRG) updates the DBF while the production index is detached, then reopens the file and rebuilds the tags with `REINDEX`.
- [MEMO.PRG](MEMO.PRG) tests bidirectional exchange of an indexed DBF containing empty, short, and multi-block dBASE IV DBT memos.

```sh
python3 referenz/dbfmdx.py
python3 referenz/dbfmdx.py --dos
```
