# Fall 45: Packformate der Clipper Tools

[English](README.en.md)

`CHARPACK()` schreibt Lauflängenkodierung mit der Kennung `9E9E` und
Wörterbuchkodierung mit der Kennung `EEEE`. Der Referenzfall prüft Blockgrenzen
bei 255 und 256 Bytes, NUL und FF, Frequenzüberläufe sowie Wörterbücher mit bis
zu 255 verschiedenen Bytes. Bei 256 verschiedenen Bytes bleibt die Eingabe
unverändert. Kurze Wörterbuchfälle zeigen, wann Clipper die Eingabe unverändert
zurückgibt und wann das gepackte Ergebnis gleich lang oder sogar länger ist.

`CHARUNPACK()` liest beide Formate. Das Programm vergleicht den gesamten
entpackten Inhalt jedes Packtests mit der Eingabe. Es liest außerdem zwei
vorgegebene Bytefolgen und prüft die unveränderte Durchgabe ungepackter Daten.
Für längere Ergebnisse zeigt das Protokoll die Länge und je 24 Bytes vom
Anfang, aus der Mitte und vom Ende.

```sh
python3 referenz/programm.py fall45
python3 referenz/programm.py --dos fall45
```

Der frische DOS-Lauf nutzt das unveränderte CA-Clipper 5.3 Intl. mit
`CT53.LIB` aus dem Tools-3.0b-Patch. Die Hexausgabe erzeugt das Prüfprogramm
selbst. [DOS-Referenzumgebung](../README.md#lokale-dos-werkzeuge-einrichten)
