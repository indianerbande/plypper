# Fall 141 – CT.CH, Tabellen und Zeitgeber

[English](README.md)

Das Programm öffnet mit `USE … INDEX …` eine indizierte Tabelle und prüft Alias und Sortierung. Bei `CSETRDONLY(.T.)` meldet ein Schreibversuch auf ein Feld den DOS-Fehler DBFNTX/1025. Der Feldinhalt bleibt erhalten. Der Vergleich prüft außerdem das Zurücksetzen der Cursorform durch `SETCURSOR()` mit eingebundenem `CT.CH`.

`SETTIC(.T.)` startet den beschleunigten Zähler neu. `GETTIC()` liest den Stand. Der DOS-Vergleich prüft Fortschritt und Neustart anhand von Bedingungen, damit die Prozessorgeschwindigkeit das Ergebnisprotokoll nicht verändert. `SETTIC()` ohne Argument beendet den beschleunigten Lauf im Referenzprofil. `ISANSI()` wird einschließlich der auf Standardausgabe geschriebenen Escape-Sequenz geprüft. Der Test liest die mit `SHOWTIME()` eingeblendete Uhr direkt aus den Bildschirmzellen.

```sh
python3 referenz/programm.py fall141
python3 referenz/programm.py --dos fall141
```
