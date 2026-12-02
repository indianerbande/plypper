# Fall 51 – Laufzeitoptionen

[English](README.en.md)

Das Programm verbindet Abfragen und Änderungen mit `SET()` mit den
entsprechenden Clipper-Befehlen. Es prüft Rückgabewerte, Datumsformat und
Epochengrenze, Dezimalstellen, Eingabeoptionen und Datenbankoptionen.
Änderungen an `SET EXACT` und `SET DELETED` beeinflussen im selben
Programm einen Zeichenkettenvergleich und die DBF-Navigation.

Der Referenzlauf bindet DBFNTX ein. Clipper meldet den anfänglichen Wert
von `SET EXCLUSIVE` in diesem Programm als wahr. In einem separaten
Originalprogramm ohne DBF-Aufrufe war der anfängliche Wert falsch. Plypper
verwendet den DBFNTX-Standard in beiden Situationen.

Ausgaben, Diagnosen und Status stimmen für die 46 Ergebnisse des
Referenzprogramms mit CA-Clipper 5.3 Intl. überein.

```sh
python3 referenz/programm.py fall51
python3 referenz/programm.py --dos fall51
```
