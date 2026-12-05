# Fall 210 · DBFNDX · Änderungen, Reindexierung und Memos

[English](README.md) · [DBFNDX-Referenz](../../../docs/referenz/dbfndx.de.md)

Der Test ändert und ergänzt Datensätze mit einer unter DOS angelegten DBF und allen fünf NDX-Indizes aus Fall 209. Er prüft Suchen nach geänderten Schlüsseln, das Sichtbarkeitskennzeichen `SET DELETED`, die Originaldiagnose für `INDEX … DESCENDING` sowie die vollständige Indexreihenfolge nach `REINDEX` und `PACK`. Der Vergleich umfasst die DBF-Datensätze. CA-Clipper liest die von Plypper geänderten Dateien im frischen DOS-Lauf erneut.

[MEMO.PRG](MEMO.PRG) prüft den Dateiaustausch einer indizierten DBF mit einem leeren und einem mehrblockigen DBT-Memo zwischen CA-Clipper und Plypper.

```sh
python3 referenz/dbfndx.py
python3 referenz/dbfndx.py --dos
```
