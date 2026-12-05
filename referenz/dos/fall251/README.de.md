# Fall 251 · CLIPPER.LIB · Abfrage von BIOS-Tastatureingaben

[English](README.md) · [Unterstützung der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der DOS-Lauf schickt die rechte Pfeiltaste und danach den Buchstaben `q` in zwei Zeitintervallen an den BIOS-Tastaturpuffer. Plypper erhält dieselben Tasten über die Terminaleingabe. Das Programm fragt die Tasten mit `NextKey()` ab und liest sie mit `Inkey(0)`. Für jeden Schritt zeichnet es die vorgemerkten und zuletzt gelesenen Codes auf. Der IDE-Textpanel-Test führt dasselbe PRG mit JSON-Tastenmeldungen aus.

Mit `python3 referenz/programm.py fall251` gegen die Aufzeichnung testen. `--dos` startet zusätzlich das Original.
