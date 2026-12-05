# Fall 236 · CLIPPER.LIB · Benutzerdefinierte CDX-Ordnungen

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test stellt einen CDX-Tag auf benutzerdefinierte Pflege um und prüft das manuelle Löschen und Hinzufügen mit `DBOI_KEYDELETE` und `DBOI_KEYADD`. Der geprüfte DOS-Treiber berechnet den Schlüssel aus dem aktuellen Datensatz. Der Vergleich prüft außerdem das Anhängen eines Satzes, das erneute Öffnen, `PACK`, `REINDEX` und das erneute Umschalten des Kennzeichens.

Das Leseprogramm prüft das gespeicherte Kennzeichen, die Schlüsselwerte und die Satznummern mit Dateien aus beiden Laufzeiten. `python3 referenz/programm.py fall236` nutzt die gespeicherten DOS-Dateien. Mit `--dos` lesen DOS und Plypper auch die frisch erzeugten Dateien des jeweils anderen Systems.
