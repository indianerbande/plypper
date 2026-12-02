# Fall 39 – Absteigende NTX-Indizes

[English](README.en.md)

`CHECK.PRG` erzeugt eine DBF mit 30 Datensätzen und drei NTX-Dateien für absteigende Zeichen- und Zahlenschlüssel sowie `UNIQUE`. Die langen Zeichenschlüssel verteilen sich über mehrere Indexseiten. `SEEK "MID"` findet zuerst `MIDWEST`. Die Suche mit auf Feldbreite aufgefülltem Schlüssel trifft die erste exakte Dublette. Die weiteren Suchen prüfen harte Fehlschläge, `SOFTSEEK` an beiden Grenzen sowie negative Zahlenschlüssel.

`READ.PRG` ändert Schlüssel, fügt einen Datensatz an und prüft die Reihenfolge nach `COMMIT`, Wiederöffnen und `REINDEX`. Bei einer Schlüsseländerung landet der Datensatz zunächst hinten in der Gruppe gleicher Schlüssel. Beim Neuaufbau ordnet Clipper diese Gruppe nach Datensatznummer. Der Originallauf liefert NTX-Signatur `0x0007` und das gesetzte Kennzeichen für absteigende Schlüssel.

Der Referenzrunner vergleicht Ergebnisdateien, DBF-Datensätze, Compilerdiagnosen und Programmstatus. Mit `--dos` führt er beide Programme mit CA-Clipper 5.3 Intl. in DOSBox-X aus und lässt Clipper und plypper die Dateien des jeweils anderen öffnen und aktualisieren.

```sh
python referenz/programm.py fall39
python referenz/programm.py --dos fall39
```
