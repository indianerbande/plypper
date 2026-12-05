# Fall 217 · DBXStore · Typisierte Werte und Binärdaten

[English](README.md) · [DBXStore-Referenz](../../../docs/referenz/dbxstore.de.md)

Der Test legt eine JMS/BIN-Datei an und öffnet sie erneut schreibgeschützt. `DBXAdd()` und `DBXGet()` prüfen Zeichenketten, Zahlen, Datum, logische Werte, NIL und verschachtelte Arrays. Eine Binärzeichenkette mit 8.195 Bytes enthält alle 256 Bytewerte. Eine zweite Binärzeichenkette prüft die Kompression. Der Vergleich prüft die Binärausgaben, die serialisierten Array-Daten und die gesamte neu erzeugte DBX-Datei bytegenau.

Das [OMF-Verzeichnis](erwartet/EXPORTS.TXT) erfasst alle 43 öffentlichen Symbole des Originalarchivs. `python3 referenz/dbxstore.py` führt diesen Fall und [Fall 218](../fall218/README.de.md) aus. Mit `--dos` werden frisch erzeugte Dateien in beide Richtungen ausgetauscht.
