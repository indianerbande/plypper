# Fall 67 – CDX-Schlüsseltypen und Eindeutigkeit

[English](README.en.md)

Der Ablauf prüft einen zusammengesetzten Ausdruck mit `UPPER()`,
Datums- und logische Felder, negative Dezimalwerte, Eindeutigkeit
und die Reihenfolge gleicher Schlüssel in einem absteigenden Tag.
Die beiden Laufzeiten suchen auch in den Dateien des jeweils
anderen Systems.

Der frische Vergleich verwendet CA-Clipper 5.3 Intl. und die
mitgelieferten Treiberbibliotheken. Er prüft die Diagnose, den
Exit-Status und die Dateiausgabe nach dem Austausch.

```sh
python3 referenz/programm.py fall67
python3 referenz/programm.py --dos fall67
```
