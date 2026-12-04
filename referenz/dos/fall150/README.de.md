# Fall 150 · Dateiauswahl und Laufwerke in OOP.LIB

[English](README.md)

`NCWindow()` zeigt Dateien im DOS-8.3-Format an. Das Prüfprogramm erzeugt zwei Dateien mit festem Zeitstempel. Es öffnet das Fenster, bestätigt eine Auswahl mit Enter, markiert mit Einfügen die erste Datei und übernimmt anschließend die zweite. Drei Ausschnitte des Fensters vergleichen Zeichen und VGA-Attribute einschließlich der Statuszeile für markierte Dateien. Der DOS-Vergleich umfasst 262 Protokollzeilen und 1.040 Bildschirmzellen. [Prüfprogramm](CHECK.PRG) · [DOS-Protokoll](erwartet/RESULT.TXT) · [Fensterausschnitte](erwartet/WINDOWS.BIN)

| Aufruf | Im DOS-Lauf geprüft |
| --- | --- |
| `NCWindow()`, `MarkFiles()` | Farben, Koordinaten, schreibgeschützte Fensternummer, sortierte Dateiliste und Markierungen. Ein programmeigener Fehlerblock und `ReadModal()` geben das Muster `*.OOP` vor und prüfen Auswahl und Aufheben der Markierung. |
| `FilesAsBar()`, `Bar2File()`, `PrepName()` | 8.3-Spalten und Sonderzeichen, Leerzeichen, Verzeichnisse, versteckte Dateien, Systemdateien, Größen, Datum, Uhrzeit und per Referenz geänderte Argumente. |
| `NameOf()`, `Upright()` | `NameOf("lOng")` liefert für CHECK.EXE den Namen `CHECK.lOn`. `Upright("hELLo")` liefert `HELLo` und erhält die Eingabevariable. |
| `GetMedia()`, `ForUpdate()` | Format der Laufwerksbezeichnungen, Erhalt des aktiven Laufwerks und Bestätigung der Meldung mit Enter. Die Zahl verfügbarer Laufwerke hängt vom System ab. |

Beim frischen DOS-Lauf liest der Vergleich die öffentlichen Namen des Moduls OOP aus der Blinker-Map. Ein separater Test prüft zu allen 62 Namen den Eintrag im Plypper-Linker und die zugeordnete Laufzeitfunktion. [DOS-Exportliste](erwartet/EXPORTS.TXT) · [Test der Exporte](../../../tests/test_oop_exports.py)

Gespeicherte Ergebnisse mit `python3 referenz/programm.py fall150` prüfen. Für einen neuen DOS-Lauf `OOP_ROOT` wie in Fall 148 setzen und `python3 referenz/programm.py --dos fall150` ausführen. [Referenzumgebung](../fall148/README.de.md)
