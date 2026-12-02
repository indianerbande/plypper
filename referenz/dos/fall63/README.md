# Fall 63 – Class(y)-Klassenvariablen mit SHARED

[English](README.en.md)

Ausgangspunkt ist eine Klasse mit einer normalen Klassenvariable und
einer mit `SHARED` deklarierten Variablen. Beide Klassen starten mit
`NIL`. Der Ablauf schreibt über die Oberklasse, die Unterklasse und
das Klassenobjekt einer Instanz. Normale Klassenvariablen bleiben
getrennt.

Unter Clipper 5.3 Intl., Class(y) 2.4b und Blinker 6 im Real Mode
liefert der Zugriff auf die gemeinsame Variable nach einer Zuweisung
weiterhin `NIL`. Plypper speichert den Wert gemeinsam, wie im
Class(y)-Handbuch beschrieben. Die Suite prüft beide Ausgaben
jeweils gegen ihre eigene Datei `RESULT.TXT` oder `PLYPPER.TXT`.

```sh
python3 referenz/programm.py fall63
python3 referenz/programm.py --dos fall63
```
