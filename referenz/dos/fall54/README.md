# Fall 54 – Dateierstellung und Überschreibschutz

[English](README.en.md)

Der Ablauf prüft `CSETSAFETY()` und seine Wirkung auf Kopien,
Anhängen und schreibende Aufrufe von `STRFILE()`. Er prüft Schreiben
mit Versatz, Anhängen und Kürzen, DOS-Dateiattribute bei der Erstellung
sowie das Löschen einer Datei oder mehrerer Treffer per Platzhalter.

Die 46 Ausgabezeilen stimmen mit CA-Clipper 5.3 Intl. und der Bibliothek
aus dem Clipper-Tools-3.0b-Patch überein. Auf FAT kann ein durch Versatz
entstandener Bereich beim Original frühere Sektorinhalte zeigen.
Plypper liefert für den ausgelassenen Bereich Nullbytes. Der Referenzfall
vergleicht Länge und geschriebene Bytes.

```sh
python3 referenz/programm.py fall54
python3 referenz/programm.py --dos fall54
```
