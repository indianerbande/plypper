# Case 210 · DBFNDX · Updates, rebuilding, and memos

[Deutsch](README.de.md) · [DBFNDX reference](../../../docs/referenz/dbfndx.md)

The test updates and appends records to the DBF and all five NDX indexes created by DOS in case 209. It checks seeks after key changes, `SET DELETED`, the original diagnostic for `INDEX … DESCENDING`, and the full index order after `REINDEX` and `PACK`. The comparison includes the DBF records. In a fresh run, CA-Clipper reopens the files updated by Plypper.

[MEMO.PRG](MEMO.PRG) tests file exchange of an indexed DBF with an empty and a multi-block DBT memo between CA-Clipper and Plypper.

```sh
python3 referenz/dbfndx.py
python3 referenz/dbfndx.py --dos
```
