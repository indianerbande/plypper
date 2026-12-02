# Fall 57 – Bildschirmfarben und Textdateien

[English](README.en.md)

Der Ablauf prüft `COLORWIN()` und `COLORREPL()` an Ausschnitten
mit mehreren Farbattributen. `SCREENFILE()` speichert Zeichen und
Attribute. Der Test prüft Anhängen, Schreiben ab Dateioffset und
Kürzen. `FILESCREEN()` stellt auch Teilinhalte wieder her.
Endet die Datei mit einem einzelnen Zeichenbyte, behält diese
Zelle ihr bisheriges Farbattribut.

Der getestete VGA-Treiber speichert und lädt einen Ausschnitt von
25 × 80 Zeichen und Attributen mit insgesamt 4.000 Bytes. Auch
`SETMODE(50, 80)` ändert diese Dateigröße nicht. Beim Laden
bleiben die Zeilen ab 25 erhalten. Alle 29 Ausgabezeilen stimmen
mit CA-Clipper 5.3 Intl. und Tools 3.0 US/Canada überein.

```sh
python3 referenz/programm.py fall57
python3 referenz/programm.py --dos fall57
```
