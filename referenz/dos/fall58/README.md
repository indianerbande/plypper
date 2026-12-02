# Fall 58 – Logische Tools-Einstellungen

[English](README.en.md)

Acht CSET-Schalter teilen ihre Werte mit den entsprechenden
Clipper-Befehlen. `CSETALL()` speichert einen 21 Zeichen langen
Zustand und gibt beim Wiederherstellen den bisherigen Zustand zurück.
Datumsjahrhundert, Eingabemodus und Datenbankoptionen wirken nach
dem Wiederherstellen sofort. Dezimalstellen und Vorgabeverzeichnis
behalten ihre aktuellen Werte.

Plypper setzt in diesem Profil die acht abgenommenen Schalter um.
Die anderen Zeichen des Profils bleiben beim Speichern und
Wiederherstellen erhalten. Alle 33 Ausgabezeilen stimmen mit
CA-Clipper 5.3 Intl. und Tools 3.0 US/Canada überein.

```sh
python3 referenz/programm.py fall58
python3 referenz/programm.py --dos fall58
```
