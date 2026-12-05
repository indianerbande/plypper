# Fall 218 · DBXStore · Änderungen und Verzeichnisblöcke

[English](README.md) · [DBXStore-Referenz](../../../docs/referenz/dbxstore.de.md)

Der Test öffnet die Datei aus [Fall 217](../fall217/README.de.md), ersetzt ein Array, löscht einen Wert, nutzt dessen Datensatznummer erneut für Binärdaten und kopiert das Array über die Raw-Funktionen. Nach erneutem Öffnen prüft er die neuen Binärdaten, die Cursorgrenzen und den abgewiesenen Schreibversuch über einen schreibgeschützten Handle.

Eine separate Datei enthält 2.049 Einträge. Der Vergleich prüft die Datensätze an der Verzeichnisgrenze und vergleicht die gesamte Datei bytegenau mit DOS. `python3 referenz/dbxstore.py` führt beide Fälle aus. Mit `--dos` wird der Austausch mit dem Original wiederholt.
