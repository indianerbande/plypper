# Case 235 · CLIPPER.LIB · CDX keys, order and scopes

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test compares key types, widths and values, changes to descending order, scopes on active and named tags, and distinct-key skips in both directions. It covers logical and raw counts and positions with filters, scopes and deleted records. It records that both counts still include records that `SET DELETED ON` hides during navigation. It also checks the number of included keys during a conditional index build with two callback intervals.

The tested CA-Clipper 5.3 CDX driver returns a numeric item type for `DBOI_KEYTYPE`. `DBOI_POSITION` reads the position even when a fourth argument is present. The tested code block, key-decimal, locking and global-setting operations return `.F.`. Plypper uses the attached tags to classify simple comparison filters and logical combinations for `DBOI_OPTLEVEL`.

Run `python3 referenz/programm.py fall235` against the recording. Add `--dos` to rerun the original.
