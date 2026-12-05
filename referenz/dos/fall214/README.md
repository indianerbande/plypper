# Case 214 · DBFMEMO · Update memos and an indexed key

[Deutsch](README.de.md) · [DBFMEMO driver](../../../docs/referenz/dbfmemo.md)

The test opens the DOS files from [case 213](../fall213/README.md) in shared mode. It locks individual records, renames the indexed key `LONG` to `LATER`, replaces one memo with 1,121 bytes, clears another and fills a blank memo. The replacement includes NUL, a DOS EOF byte and a CP437 character. The trace checks `DbSeek()`, `Found()`, `Eof()` and `RecNo()` before and after reopening the table and index.

The comparison checks the full saved memo bytes and the DBF record layout. In a fresh run, DOS updates a table created by Plypper, and DOS reads an original table updated by Plypper. Run both cases with `python3 referenz/dbfmemo.py` or add `--dos` for the fresh comparison.
