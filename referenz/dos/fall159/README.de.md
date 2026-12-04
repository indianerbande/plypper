# Fall 159 · RCOOP-Dialoge, Fehlerbehandlung und DBF-Transfer

[English](README.md)

Das Programm läuft im RCOOP-Profil. Zwei Popups leeren beim Öffnen den Clipper-Tastaturpuffer. Deshalb sendet der DOS-Runner Pfeil abwärts, Eingabe und Escape über die emulierte Tastatur. Der Host erhält die entsprechenden Terminaleingaben. Die übrigen Dialoge steuert der Tastaturpuffer von Clipper. Eine Tastenfunktion sichert den Bildschirm bei geöffnetem Dialog. [Prüfprogramm](CHECK.PRG) · [Erwartete Ausgabe](erwartet/RESULT.TXT)

| Vergleich | Was geprüft wird |
| --- | --- |
| Dialoge | Popups, Ja/Nein-Abfrage, Dialog mit mehreren Schaltflächen, Zeicheneingabe mit Eingabemaske, Cursorposition, Referenzparameter, aktives GET und die der Tastenfunktion gemeldete Aufrufstelle. Die VGA-Bytes erfassen Zeichen, Farben und Schatten. [Acht vollständige Bilder](erwartet/DIALOGS.BIN) · [Bildausschnitte](erwartet/SCREENS.BIN) |
| Drucker | Der BIOS-Status beträgt in der DOS-Referenzumgebung 144 für den Standardport und die Ports 0 und 1 sowie 2 für die Ports 2 und 3. Die RCOOP-Druckerprüfung gibt NIL zurück. |
| Fehler | Division durch null liefert 0. Bei Freigabe- und Anhängesperrfehlern setzt die Bibliothek das über NetErr() lesbare Kennzeichen. Der Runner prüft Fehlerargumente, Aufrufstapel mit Zeilennummern, Leerzeichen und Dateiende. Beim Zeitstempel prüft er das Format und lässt Datum und Uhrzeit variieren. [DOS-Fehlerprotokoll](erwartet/ERRFILE.LOG) |
| Datenbanken | DBAddFields() erzeugt die erweiterte Struktur, DBTransfer() kopiert zwei Datensätze. Anschließend prüft das Programm Öffnen, Satz- und Dateisperre, Anhängen und Schließen. Der Runner vergleicht Feldstruktur und Datensätze der erzeugten DBF. [DOS-Tabelle](erwartet/COPIED.DBF) |
| Konfiguration | Der Editor schaltet einen logischen Wert um, meldet alten und neuen Wert und speichert eine geänderte Zeichenfolge. Drei vollständige Bildschirmbilder zeigen die beiden DBF-Fortschrittsanzeigen und das aktive GET im Konfigurationseditor. [DBF- und Editor-Bilder](erwartet/DBWORK.BIN) |

`python3 referenz/programm.py fall159` prüft die gespeicherten Ergebnisse. Mit `--dos` wird das Programm mit der Originalbibliothek neu übersetzt, gelinkt und ausgeführt. [Testumgebung](../../../docs/referenz/rcoop.de.md)
