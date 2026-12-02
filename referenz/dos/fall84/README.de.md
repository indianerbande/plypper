# Fall 84 – Class(y)-Felder mit READONLY

[English](README.md)

`VAR … READONLY`, `VAR … RO` und `CLASS VAR … READONLY` begrenzen den
Schreibzugriff. Der Referenzlauf prüft mehrere Namen in einer Deklaration,
einfache und zusammengesetzte Zuweisungen sowie Lesen und Schreiben aus
der deklarierenden Klasse, aus einer Unterklasse und von außen.

Die Class(y)-2.4b-Bibliothek erlaubt Schreibzugriffe auf exportierte
`READONLY`-Felder aus der deklarierenden Klasse und ihren Unterklassen.
Bei geschützten Feldern darf nur die deklarierende Klasse schreiben. Der
Lauf erfasst auch den Fehler beim Schreiben auf ein verborgenes
`RO`-Feld aus der deklarierenden Klasse. Ein zurückkehrender Fehlerblock
lässt das Feld unverändert und die Zuweisung liefert `NIL`.

20 Ausgabezeilen, Compilerdiagnosen und Programmstatus stimmen mit
CA-Clipper 5.3 Intl., Class(y) 2.4b und Blinker 6 überein. Zur Einrichtung
siehe [Fall 60](../fall60/README.de.md).

```sh
python3 referenz/programm.py fall84
python3 referenz/programm.py --dos fall84
```
