# Fall 220 · CLIPPER.LIB · Arrays, DBF-Metadaten und Datensatzsperren

[English](README.md) · [Stand der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test prüft das letzte Array-Element, die Tabellenendung, Kopf- und Datensatzgröße sowie das Kopfdatum mit und ohne geöffnete DBF. Er sperrt einzelne Datensätze in einer gemeinsam geöffneten Tabelle, prüft die Reihenfolge der Sperrliste, gibt einen Datensatz frei und kontrolliert den Zustand nach dem Freigeben aller Sperren und bei einer Dateisperre.

`python3 referenz/programm.py fall220` vergleicht mit der Aufzeichnung. `--dos` wiederholt den Vergleich gegen das Original.
