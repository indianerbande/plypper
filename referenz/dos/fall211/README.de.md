# Fall 211 · DBFMDX · Produktionstags, Sortierung und Suche

[English](README.md) · [DBFMDX-Referenz](../../../docs/referenz/dbfmdx.de.md)

CA-Clipper erzeugt mit `DBFMDX.LIB` die Produktionsdatei `ITEMS.MDX` und die separate Indexdatei `LOOKUP.MDX`. Die Tags verwenden Zeichen-, Zahlen- und Datumsschlüssel, absteigende Sortierung, einen eindeutigen Ausdruck und eine `FOR`-Bedingung. Ein Tag mit 104 Byte breiten Schlüsseln enthält mehrere Baumebenen.

Plypper öffnet die DOS-Dateien und vergleicht Taglisten, vollständige Satzreihenfolgen sowie Treffer, Satznummern und EOF-Zustände von `DbSeek()`. Die Abfragen umfassen Duplikate, Teiltreffer, Soft Seek und die Stellenzahl bei Suchen in absteigenden Zahlentags. Der Test prüft bytegleich, dass das Lesen die Originaldateien unverändert lässt. In einem frischen DOS-Lauf öffnet CA-Clipper auch die von Plypper erzeugten Dateien.

```sh
python3 referenz/dbfmdx.py
python3 referenz/dbfmdx.py --dos
```

[Exportinventar](erwartet/EXPORTS.TXT) · [Vergleichsausgabe](erwartet/RESULT.TXT)
