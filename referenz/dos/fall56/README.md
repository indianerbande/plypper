# Fall 56 – Suchzustände und Zeichenketten

[English](README.en.md)

Der Ablauf speichert und reaktiviert die laufende Token- und Dateisuche.
Er prüft die unmittelbar angrenzenden Trenner von `TOKEN()` sowie
`STRSWAP()` mit einem oder zwei Referenzparametern. Alle 42
Ausgabezeilen stimmen mit CA-Clipper 5.3 Intl. und Tools 3.0 US/Canada
überein, sofern das Host-Dateisystem dieselbe Suchreihenfolge liefert.
`FILESEEK()` übernimmt die Aufzählungsreihenfolge des Hosts. Auf einem
anderen Dateisystem kann dieser Vergleich daher bei den Dateinamen und
deren Metadaten abweichen.

`SAVETOKEN()` liefert 15 Byte und `SAVEFSEEK()` 45 Byte. Die
Schnappschüsse enthalten in Clipper laufzeitgebundene Informationen.
Plypper verwendet eigene undurchsichtige Werte derselben Länge, die das
jeweilige Programm während desselben Laufs wiederherstellen kann. Eine
wiederhergestellte Dateisuche setzt denselben DOS-Suchcursor fort. Wurde
dieser Cursor bereits weitergeschaltet, beginnt er auch nach einer
zweiten Wiederherstellung an seiner aktuellen Position.

```sh
python3 referenz/programm.py fall56
python3 referenz/programm.py --dos fall56
```
