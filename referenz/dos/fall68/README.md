# Fall 68 – Separate CDX-Dateien

[English](README.en.md)

Clipper und plypper legen neben dem strukturellen CDX ein zweites
CDX an. Der Ablauf vergleicht die Tags beim Öffnen, die aktive
Reihenfolge nach `SET INDEX TO` und `USE … INDEX` und prüft
Schlüsseländerungen in beiden Dateien.

Der frische Vergleich verwendet CA-Clipper 5.3 Intl. und die
mitgelieferten Treiberbibliotheken. Er prüft die Diagnose, den
Exit-Status und die Dateiausgabe nach dem Austausch.

```sh
python3 referenz/programm.py fall68
python3 referenz/programm.py --dos fall68
```
