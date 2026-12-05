# Fall 212 · DBFMDX · Änderungen, Tagpflege und Memos

[English](README.md) · [DBFMDX-Referenz](../../../docs/referenz/dbfmdx.de.md)

Die unter DOS erzeugten Dateien aus Fall 211 werden gemeinsam geöffnet. Der Vergleich prüft Schlüsseländerungen, Einfügungen, Aktualisierung bedingter Tags, logisches Löschen sowie die vollständigen Satzreihenfolgen nach `REINDEX` und `PACK`. CA-Clipper liest die von Plypper geänderten Dateien im frischen DOS-Lauf erneut.

- [TAGOPS.PRG](TAGOPS.PRG) löscht Produktionstags und öffnet die leere MDX erneut.
- [DETACH.PRG](DETACH.PRG) ändert die DBF mit abgehängtem Produktionsindex und baut dessen Tags nach dem Wiederöffnen mit `REINDEX` wieder auf.
- [MEMO.PRG](MEMO.PRG) prüft den Dateiaustausch einer indizierten DBF mit leeren, kurzen und mehrblockigen dBASE-IV-DBT-Memos in beide Richtungen.

```sh
python3 referenz/dbfmdx.py
python3 referenz/dbfmdx.py --dos
```
