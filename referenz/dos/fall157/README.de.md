# Fall 157 · RCOOP-Systemtabellen, Benutzer, Skripte, Registry und Hilfe

[English](README.md)

Der Test linkt die installierten Bibliotheken RCOOP, Clipper, Clipper Tools und SuperClass. Drei Funktionen des Prüfprogramms liefern das Registry-Verzeichnis (`FindSysTable()`), eine Farbe (`SelectColor()`) und einen Drucker (`GetPrinter()`). Dateinamen und Farben der Hilfe legt das Programm in öffentlichen Speichervariablen fest. [Prüfprogramm](CHECK.PRG) · [Linkereinstellungen](programm.lnk)

| Bereich | Was der DOS-Vergleich prüft |
| --- | --- |
| Profile und Skripte | Suche nach Abschnitten und Variablen unabhängig von der Großschreibung, Ersetzen von Wert und Typ, Abfrage des n-ten Treffers und Rückgabe bei fehlendem Treffer. Nach dem Schreiben und erneuten Lesen bleiben die Skripteinträge erhalten. Ein zweiter Schreibvorgang legt eine Sicherung an, additives Lesen hängt Einträge an, ein ungültiges Kommando erzeugt einen Protokolleintrag. |
| Benutzer | Doppelte Berechtigungsstufen werden zusammengefasst. Die Umwandlung in ein verschlüsseltes Memofeld erhält die Stufen. Der Test speichert einen Benutzer, prüft ein falsches und ein richtiges Passwort mit abweichender Großschreibung und Rand-Leerzeichen und liest Kürzel und Stufen zurück. Die Anmeldung per Tastatur prüft Name und verdecktes Passwortfeld. |
| Systemtabellen | Anlage und Feldanzahl von USER, EVENTS, COLORS, EQUATION und PRINTER. Der Test erzeugt ein Verzeichnis, sucht konfigurierte und unbekannte Aliasse und öffnet und schließt USER. |
| Hilfe | Anlegen von DBF, DBT und Index auf Prozedur und Variable. Der Test schreibt einen Hilfesatz, zerlegt seine Verweise, zentriert das Fenster, öffnet die Hilfe über Kennung und Aufrufkontext und prüft Übernahme und Abbruch im Dialog für die Hilfedaten. Bei aktivem SCOREBOARD zeichnet READ die Einfügeanzeige am oberen Bildschirmrand außerhalb des restaurierten Dialogbereichs. |
| Registry | Eine neue Registry legt einen indizierten Wurzeleintrag an. Der Test fügt zwei Kinder ein, zählt Kinder und Geschwister, springt zum Elternsatz, löscht einen Zweig und öffnet den Browser erneut. Das installierte `Registry:FindEntry()` liefert auch für einen vorhandenen Schlüssel falsch. Die Kennung belegt ein 255 Byte breites DBF-Feld. Der Zeichenindex verwendet 256 Byte pro Schlüssel. |

Die Sollwerte umfassen 111 Ausgabezeilen und acht vollständige VGA-Bilder mit jeweils 80×25 Zellen. Die Bilder zeigen Hilfefenster und Verweise, die geöffnete und geschlossene Eingabemaske, Login- und Passwortfeld sowie den Registry-Browser mit Namenseditor. Der Test benennt ein Kind um, fügt über das Auswahlmenü ein Kind hinzu und löscht es mit Bestätigung. Er prüft die Änderungen an Referenzparametern von Script, Profile, Level, SysTable und User. Beim Einlesen der DBX-Datei mit SDB2Object() bleibt der gespeicherte Typ Memo erhalten und der ausgelesene Wert lautet ON. [DOS-Ausgabe](erwartet/RESULT.TXT) · [VGA-Bilder](erwartet/WINDOWS.BIN)

Das Leseprogramm durchläuft den Registry-Index und sucht ein Kind über seine Punktkennung. Drei weitere Sätze haben 86 Ebenen und auf den ersten 256 Byte identische Indexschlüssel. Beim frischen DOS-Lauf öffnet Clipper auch die von Plypper geschriebenen DBF-, DBT- und NTX-Dateien. Der Vergleich prüft Satzreihenfolge, Enden der Kennungen und Memoinhalte. [Leseprogramm](READ.PRG) · [Leseergebnis](erwartet/lesen/RESULT.TXT)

`python3 referenz/programm.py fall157` vergleicht mit den gespeicherten Ergebnissen. Für einen frischen DOS-Lauf `RCOOP_ROOT` auf die Installation mit Originalbibliotheken und Headern setzen und `python3 referenz/programm.py --dos fall157` ausführen.
