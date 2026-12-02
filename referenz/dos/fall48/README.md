# Fall 48 – Verzeichnisse und Dateimetadaten

[English](README.en.md)

Das Programm legt ein Verzeichnis an, wechselt hinein und zurück und löscht
es anschließend. Es prüft DOS-Dateinamen und Fehlercodes bei fehlenden
Pfaden sowie beim Entfernen des aktuellen oder eines nicht leeren
Verzeichnisses. Ein bereits geöffneter NTX-Index bleibt beim
Verzeichniswechsel aktiv. Die Änderung ist nach dem Wiederöffnen im
ursprünglichen Verzeichnis auffindbar.

`SETFDATI()` und `FILEDATE()`/`FILETIME()` prüfen Schaltjahr,
ausgelassene und ungültige Werte sowie die DOS-Auflösung von zwei Sekunden.
`SETFATTR()` prüft Archiv- und Schreibschutzattribute. Auf Windows
verwendet plypper die nativen Dateiattribute. Auf POSIX-Systemen ist
Schreibschutz für normale Dateien und Verzeichnisse verfügbar, die
übrigen einstellbaren DOS-Attributbits verwenden die Windows-Abbildung.

Der frische Referenzlauf verwendet CA-Clipper 5.3 Intl. und Tools 3.0
US/Canada auf einem für diesen Lauf erzeugten FAT12-Abbild. Damit werden
explizit gesetzte Zeitstempel durch DOSBox-X gespeichert.
[DOSBox-X-Dokumentation zu Abbildern](https://dosbox-x.com/wiki/Guide%3AManaging-image-files-in-DOSBox%E2%80%90X)

```sh
python3 referenz/programm.py fall48
python3 referenz/programm.py --dos fall48
```
