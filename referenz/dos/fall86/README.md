# Fall 86 – Rahmen und Bildschirmbereiche

[English](README.en.md)

`@ … BOX` zeichnet einen Rahmen mit acht Rahmenzeichen und einem
optionalen neunten Füllzeichen. Geprüft werden kurze und leere Rahmen,
numerische Rahmenstile, die aktuelle Textfarbe sowie `COLOR` mit einer
Farbangabe. Der Lauf erfasst außerdem einzeilige und einspaltige Rahmen,
vertauschte Eckkoordinaten und Zeichnen am Bildschirmrand.

`@ … CLEAR TO` füllt das sichtbare Rechteck mit Leerzeichen in der
aktuellen Textfarbe und setzt den Cursor auf die angegebene linke obere
Ecke. Das Protokoll erfasst auch einen einzelnen gelöschten Bildschirmplatz,
vertauschte Koordinaten und Rechtecke über den Bildschirmrand hinaus.

71 Ausgabezeilen mit Bildschirmzeichen, VGA-Attributen und Cursorposition,
Compilerdiagnosen und Programmstatus stimmen mit CA-Clipper 5.3 Intl.
in DOSBox-X überein.

```sh
python3 referenz/programm.py fall86
python3 referenz/programm.py --dos fall86
```
