# Fall 63 – Class(y)-Klassenvariablen mit SHARED

[English](README.md)

Ausgangspunkt ist eine Klasse mit einer normalen Klassenvariable und
einer mit `SHARED` deklarierten Variablen. Beide Klassen starten mit
`NIL`. Der Ablauf schreibt über die Oberklasse, die Unterklasse und
das Klassenobjekt einer Instanz. Normale Klassenvariablen bleiben
getrennt.

Unter Clipper 5.3 Intl., Class(y) 2.4b und Blinker 6 im Real Mode
liefert der Zugriff auf die gemeinsame Variable nach einer Zuweisung
weiterhin `NIL`. Neu übersetzter Plypper-Bytecode verwendet denselben
Sollwert `RESULT.TXT`. Bereits mit Bytecode-Version 4 übersetzte
Programme behalten ihre gemeinsame Speicherbelegung.

```sh
python3 referenz/programm.py fall63
python3 referenz/programm.py --dos fall63
```
