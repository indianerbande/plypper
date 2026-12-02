# Fall 59 – Textausgabeeffekte und Farbumkehr

[English](README.en.md)

SAYDOWN(), SAYSPREAD() und SAYMOVEIN() schreiben in aktuellem
Standardfarbattribut. Der Ablauf prüft Richtung, Standardpositionen,
unterschiedliche Textlängen und den Cursor an den Bildschirmrändern.
INVERTATTR() und INVERTWIN() vertauschen die Farbbits. Intensität und
Blinken bleiben erhalten.

Alle 36 Ausgabezeilen stimmen mit CA-Clipper 5.3 Intl. und Tools 3.0
US/Canada überein. Die Ausgaben werden nach dem jeweiligen Aufruf
gelesen. Der Ablauf prüft keine Dauer und keine Zwischenbilder.

```sh
python3 referenz/programm.py fall59
python3 referenz/programm.py --dos fall59
```
