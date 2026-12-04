# Fall 183 · DIOCLIP5 · Originales Fax-/Telex-Menü

[English](README.md)

Lädt das unveränderte lokale FTSMLOAD.PRG aus WCL 3.0, öffnet das Menü Messages, ruft dessen ersten Eintrag auf und beendet das Menü über MenuQuit. Die Probe erfasst beim Aufruf von FTS11 den Bildschirm und schließt das Menü. Verglichen werden vier vollständige VGA-Textbilder. [CHECK.PRG](CHECK.PRG) · [RESULT.TXT](erwartet/RESULT.TXT) · [MENU.BIN](erwartet/MENU.BIN) · [FTSMLOAD.LOG](erwartet/FTSMLOAD.LOG)

`python3 referenz/programm.py fall183` vergleicht mit den gespeicherten DOS-Ergebnissen. Mit `--dos` läuft das Original erneut. [Einrichtung](../../../docs/referenz/dioclip5.de.md)
