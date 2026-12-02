# Fall 66 – DBFCDX mit FPT und mehrseitigen Tags

[English](README.en.md)

243 Datensätze belegen mehrere CDX-Blätter. Drei Tags prüfen
Zeichenschlüssel und auf- und absteigende Zahlenschlüssel.
Nach einem Wechsel zwischen den Laufzeiten wird ein Memo auf
800 Zeichen erweitert. Der zweite Lauf öffnet DBF, CDX und FPT
erneut und prüft die Werte und Suchergebnisse.

Der frische Vergleich verwendet CA-Clipper 5.3 Intl. und die
mitgelieferten Treiberbibliotheken. Er prüft die Diagnose, den
Exit-Status und die Dateiausgabe nach dem Austausch.

```sh
python3 referenz/programm.py fall66
python3 referenz/programm.py --dos fall66
```
