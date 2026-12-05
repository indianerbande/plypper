# Case 209 · DBFNDX · Opening and searching original indexes

[Deutsch](README.de.md) · [DBFNDX reference](../../../docs/referenz/dbfndx.md)

CA-Clipper uses `DBFNDX.LIB` to create a DBF and five separate NDX indexes. The keys include character strings with duplicates, signed decimal numbers, dates, and a unique expression. The fifth index uses 200-byte keys and spans several tree levels.

Plypper opens the DOS files and compares the full sort orders and the matches, record numbers, and EOF states returned by `DbSeek()`. The queries cover exact keys, prefixes, and misses with and without soft seek. The test also checks `IndexExt()`, `OrdName()`, and the behavior of `OrdDescend()`. Reading leaves the original files byte-for-byte intact. In a fresh run, CA-Clipper then opens the files created by Plypper.

```sh
python3 referenz/dbfndx.py
python3 referenz/dbfndx.py --dos
```

[Export inventory](erwartet/EXPORTS.TXT) · [Comparison output](erwartet/RESULT.TXT)
