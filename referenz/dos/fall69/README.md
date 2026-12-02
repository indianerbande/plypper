# Fall 69 – Bedingte CDX-Tags

[English](README.en.md)

Die `FOR`-Klausel verwendet ein logisches Feld und die
Löschmarkierung. Änderungen am Feld, `DELETE` und `RECALL`
aktualisieren die Tag-Mitgliedschaft. Die gespeicherte Bedingung
bleibt beim Wiederöffnen und Tauschen der Dateien wirksam.

Der frische Vergleich verwendet CA-Clipper 5.3 Intl. und die
mitgelieferten Treiberbibliotheken. Er prüft die Diagnose, den
Exit-Status und die Dateiausgabe nach dem Austausch.

```sh
python3 referenz/programm.py fall69
python3 referenz/programm.py --dos fall69
```
