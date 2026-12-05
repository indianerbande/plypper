# Fall 245 · CLIPPER.LIB · Anzeigepuffer und Palettenfunktionen

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test prüft verschachtelte Aufrufe von `DispBegin()` und `DispEnd()`, den Zähler `DispCount()` und die von `SaveScreen()` währenddessen gelesenen Zeichen und Attribute. Der Bildschirmzustand bleibt im Puffer lesbar. Die Anzeige wird beim äußersten `DispEnd()` aktualisiert.

`ColorSelect()` wählt definierte Paletteneinträge, auch wenn `SetColor()` mehr als fünf Paare erhalten hat. `COLOR.CH` enthält die fünf Standardindizes. `IsDefColor()` vergleicht die gesamte Palette mit der Startpalette. `SetBlink()` schaltet die Bedeutung des höchsten Attributbits zwischen Blinken und heller Hintergrundfarbe um. In beiden Modi bleiben die Attributbytes erhalten. Bei einem numerischen Index außerhalb der Palette behält Plypper die aktuelle Auswahl bei.

`python3 referenz/programm.py fall245` vergleicht mit der Aufzeichnung. Mit `--dos` läuft das Original erneut.
