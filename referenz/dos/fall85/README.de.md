# Fall 85 – Automatischer Aufruf einer Oberklassenmethode

[English](README.md)

Der Zusatz `, ()` oder `, (Argumente)` an einer `METHOD`-Definition ruft
die gleichnamige Oberklassenmethode vor dem Methodenrumpf auf. Mit
`, Methodenname(Argumente)` lässt sich eine andere Methode der Oberklasse
aufrufen. Die Methode arbeitet auf derselben Instanz. Der Fall prüft
den impliziten Basisinitialisierer, leere und berechnete Argumentlisten,
die Reihenfolge der Aufrufe sowie `BasicNew()` ohne Initialisierung.

Sieben Ausgabezeilen, Compilerdiagnosen und Programmstatus stimmen mit
CA-Clipper 5.3 Intl., Class(y) 2.4b und Blinker 6 überein. Zur Einrichtung
siehe [Fall 60](../fall60/README.de.md).

```sh
python3 referenz/programm.py fall85
python3 referenz/programm.py --dos fall85
```
