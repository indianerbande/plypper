# Fall 151 · Datenbanken, Ressourcen und Array-Browser in OOP.LIB

[English](README.md)

Das Prüfprogramm legt eigene DBF- und Memodateien an. Es vergleicht 152 Ausgabezeilen, die Compilerdiagnosen und den Programmstatus mit CA-Clipper und der installierten OOP.LIB. [Prüfprogramm](CHECK.PRG) · [DOS-Ausgabe in CP437](erwartet/RESULT.TXT)

| Bereich | Geprüftes Verhalten |
| --- | --- |
| `DataBase()` | Initialisierung und Vorgaben per Referenz, fehlende Datei, Öffnen und Aktivieren mit Alias, Rückkehr zur vorherigen Arbeitsumgebung, Indexaufrufe und Schließen. `:OpenIndex()` lässt die Indexliste im gemessenen Aufruf leer. `:SetOrder(2)` lässt die gespeicherte Reihenfolge bei 0, `:ReIndex()` setzt sie auf 1. `:Close()` schließt die DBF, während das Objekt weiterhin `:IsOpen == .T.` meldet. |
| `Record()` | `:NewRecord()` initialisiert drei Arrays. `:GetRecord()` sammelt Feldnamen und Werte und erstellt eine separate Kopie in `:Origin`. Der zweite Leseaufruf hängt die Felder erneut an. `:SaveRecord(n)` schreibt in Satz n, `:SaveRecord()` hängt einen Satz an. Der Test erfasst auch den direkten Leseaufruf auf einem frischen Objekt. |
| `TBArray()`, `ColorType()`, `SkipFunction()`, `AMax()`, `ATrim()`, `TBControl()` | Kopie der Ausgangsdaten, Markierungen, Farbattribute, Bildschirmkoordinaten, formatierte Zeichen-, Zahlen-, Datums- und logische Spalten. Tastaturfolgen prüfen Scrollen, Seitenwechsel, Anfang und Ende. Alle 16 unterstützten Navigationstasten durchlaufen `TBControl()`. `SkipFunction()` schreibt die begrenzte Position per Referenz zurück. |
| `Resource()`, `ResourceFile()` | Ressourcen mit Name, Kennung, Typ und Daten, Standarddateiname relativ zum Programmnamen, Öffnen mit und ohne Erzeugung, DBR-Feldstruktur mit DBT-Memo und Wiederherstellung der vorherigen Arbeitsumgebung. `:Add()` sammelt das Objekt intern. Die frisch angelegte DBR hat weiterhin null Sätze. Eine erneute Anlage hinterlässt die vorherige DBR als `.~BR`. |
| `AddFields()`, `ChangeFields()`, `HasField()`, `CompStruct()` | Neue Felddefinitionen, vorhandene Feldwerte, Memo-Inhalte und Sicherungen `.~BF` und `.~BT`. Bei bereits vorhandenen Sicherungen bleibt die nächste Änderung in der temporären Tabelle `_-_-_-_-.DBF`. `HasField()` beachtet Groß- und Kleinschreibung. Die installierte Bibliothek liefert bei `ChangeFields()` den Wert `NIL` und bei `CompStruct()` ein leeres Array, auch für eine fehlende Spalte. |

Den Abschlussdialog von `AddFields()` beantwortet eine programmeigene `WaitForKey()`-Funktion. Der letzte Schritt ruft `:Show()` für ein leeres Array auf. Unter DOS beendet dies das Programm unmittelbar mit dem zuvor gesetzten Status 7. Die Ergebnisdatei endet vor der vorgesehenen Rückkehrmarke.

Mit `python3 referenz/programm.py fall151` lassen sich die gespeicherten Werte vergleichen. Für einen frischen DOS-Lauf `OOP_ROOT` wie in Fall 148 setzen und `python3 referenz/programm.py --dos fall151` ausführen. Die zusätzlichen Python-Tests prüfen die Wiederherstellung nach Schreibfehlern sowie das Verhalten bei Schreibschutz und konkurrierender Sperre. [Referenzumgebung](../fall148/README.de.md) · [Tests zur Dateiintegrität](../../../tests/test_oop_data.py)
