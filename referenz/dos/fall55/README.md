# Fall 55 – Trigonometrie und Präzision

[English](README.en.md)

Der Fall prüft `ACOT()`, die Werte von `ATN2()` auf den Achsen und
in mehreren Quadranten sowie trigonometrische Berechnungen und
Umrechnungen. Die 79 Ausgabezeilen stimmen bei der Standardformatierung
und mit explizit zwölf Nachkommastellen mit Clipper 5.3 und Tools 3.0
US/Canada überein.

`SETPREC()` ändert in dieser Version den von `GETPREC()` gemeldeten
Wert. Die geprüften Berechnungen behalten beim Umschalten denselben Wert.
`SET DECIMALS` bestimmt die Standardformatierung neu erzeugter
Ergebnisse. Bereits gespeicherte Ergebnisse behalten ihre Stellenzahl.
[Doku der Clipper Tools 3](https://harbour.github.io/doc/clct3.html)

```sh
python3 referenz/programm.py fall55
python3 referenz/programm.py --dos fall55
```
