# Fall 47 – Dateiwerkzeuge

[English](README.md)

Ein Programm legt Testdateien an, sucht sie per Platzhalter, liest ihre
Metadaten und kopiert, erweitert und verschiebt ihre Inhalte. Die Abnahme
vergleicht 54 Ausgabezeilen mit CA-Clipper 5.3 Intl. und CA-Clipper Tools
3.0 US/Canada. Sie prüft Rückgabewerte und Dateiinhalt nach erfolgreichen
Operationen, fehlenden Quellen und einer bereits vorhandenen Zieldatei.

`FILENAME()` liefert den zuletzt gefundenen Namen. Ein direkter Aufruf
von `FILEATTR()`, `FILESIZE()`, `FILEDATE()` oder `FILETIME()` startet
eine neue Suche und ersetzt damit den Suchzustand. Die Abnahme vergleicht
Datums- und Zeitwerte als Beziehungen, damit sie bei jedem Testlauf
unabhängig vom Ausführungszeitpunkt vergleichbar bleiben.

Fall 47 prüft den Ein-Datenträger-Betrieb. [Fall 53](../fall53/README.de.md) ergänzt
Kopierzeitstempel und die Fortsetzung einer Sicherung nach einem vollen
Datenträger. [Handbuch zu CA-Clipper Tools 3](https://harbour.github.io/doc/clct3.html)

```sh
python3 referenz/programm.py fall47
python3 referenz/programm.py --dos fall47
```
