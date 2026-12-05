# Fall 228 · CLIPPER.LIB · Startreihenfolge und Filter der RDDs

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Das Programm fordert die CA-Clipper-Treiber in einer anderen Reihenfolge an, als sie beim Start registriert werden. Der Vergleich prüft die tatsächliche Reihenfolge samt den Basistreibern `DBFIV` und `_DBFCDX`, die Filter für Voll-, Transfer- und versteckte Treiber sowie die Umwandlung der Typangabe. Jede Abfrage liefert ein eigenes Array.

`python3 referenz/programm.py fall228` vergleicht mit den Aufzeichnungen. Mit `--dos` läuft der Vergleich gegen die Originaltreiber von CA-Clipper 5.3.
