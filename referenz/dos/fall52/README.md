# Fall 52 – DBFNTX-Fehler und Wiederholung

[English](README.en.md)

Der Ablauf prüft Fehler beim Öffnen von Tabellen und Indizes, leere
Arbeitsbereiche, ungültige Feldnummern und unpassende Feldwerte. Er
vergleicht die Fehlerobjekte einschließlich Dateiname, DOS-Fehlercode,
Subsystem und erlaubten Reaktionen. Der Datensatz bleibt nach einem
abgelehnten Feldzugriff erhalten.

Ein Fehlerblock lässt zwei Operationen mit der vorgesehenen
Standardreaktion zurückkehren. In einem weiteren Fall stellt der
Fehlerblock eine fehlende DBF bereit. Clipper und plypper wiederholen
daraufhin den Zugriff und melden denselben geöffneten Alias.

```sh
python3 referenz/programm.py fall52
python3 referenz/programm.py --dos fall52
```
