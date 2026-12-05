# Fall 244 · CLIPPER.LIB · Symbole und Arbeitsbereiche bei Feldblöcken

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test prüft, welche Namen vor und nach dem Erstellen einer Tabelle einen Feldblock liefern. Er erfasst Namen mit nachgestellten Leerzeichen und den Fehler für einen bekannten Namen ohne passendes Feld. Außerdem prüft er die Umwandlung von Arbeitsbereichsnummern und zeigt, dass ein Block den Feldnamen erneut auflöst, wenn im gebundenen Arbeitsbereich eine andere Tabelle geöffnet wird.

`python3 referenz/programm.py fall244` vergleicht mit der Aufzeichnung. Mit `--dos` läuft das Original erneut.
