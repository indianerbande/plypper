# Case 211 · DBFMDX · Production tags, sort order, and seeks

[Deutsch](README.de.md) · [DBFMDX reference](../../../docs/referenz/dbfmdx.md)

CA-Clipper uses `DBFMDX.LIB` to create the production index `ITEMS.MDX` and the separate index file `LOOKUP.MDX`. The tags use character, numeric, and date keys, descending order, a unique expression, and a `FOR` condition. A tag with 104-byte keys spans several tree levels.

Plypper opens the DOS files and compares tag lists, full record orders, and the match flags, record numbers, and EOF states for `DbSeek()`. The queries cover duplicates, prefixes, soft seek, and precision in descending numeric tags. The test verifies byte for byte that reading leaves the original files intact. In a fresh DOS run, CA-Clipper also opens the files created by Plypper.

```sh
python3 referenz/dbfmdx.py
python3 referenz/dbfmdx.py --dos
```

[Export inventory](erwartet/EXPORTS.TXT) · [Comparison output](erwartet/RESULT.TXT)
