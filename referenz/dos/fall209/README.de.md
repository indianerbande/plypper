# Fall 209 · DBFNDX · Originalindizes öffnen und durchsuchen

[English](README.md) · [DBFNDX-Referenz](../../../docs/referenz/dbfndx.de.md)

CA-Clipper legt mit `DBFNDX.LIB` eine DBF und fünf separate NDX-Indizes an. Die Schlüssel enthalten Zeichenfolgen mit Duplikaten, vorzeichenbehaftete Dezimalzahlen, Datumswerte und einen eindeutigen Ausdruck. Der fünfte Index verwendet 200 Byte breite Schlüssel und hat mehrere Baumebenen.

Plypper öffnet die DOS-Dateien und vergleicht die vollständigen Sortierreihenfolgen sowie die Treffer, Satznummern und EOF-Zustände von `DbSeek()`. Die Abfragen umfassen exakte Schlüssel, Teilstrings und Fehltreffer mit und ohne Soft Seek. Der Test prüft auch `IndexExt()`, `OrdName()` sowie das Verhalten von `OrdDescend()`. Die Originaldateien bleiben beim Lesen bytegleich. Beim frischen Lauf öffnet CA-Clipper anschließend die von Plypper angelegten Dateien.

```sh
python3 referenz/dbfndx.py
python3 referenz/dbfndx.py --dos
```

[Exportinventar](erwartet/EXPORTS.TXT) · [Vergleichsausgabe](erwartet/RESULT.TXT)
