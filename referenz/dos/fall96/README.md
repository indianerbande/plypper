# Fall 96 – Dateiliste mit DIRECTORY()

[English](README.en.md)

Der Lauf prüft die fünf Spalten aus `DIRECTRY.CH`, die Zeitangaben gegenüber `FileDate()` und `FileTime()`, das Schreibschutzattribut, Verzeichnisse auf Anforderung und die Textmuster für exakte Namen, `?`, `*` und Dateien ohne Erweiterung. `DIRECTORY()` läuft zwischen `FileSeek()` und `FileSize()`, damit eine Änderung am Zustand der laufenden Tools-Dateisuche auffällt. 14 Ausgabezeilen stimmen mit CA-Clipper 5.3 überein.

```sh
python3 referenz/programm.py --dos fall96
```
