# Fall 153 · OOP-System, Einstellungen, Farben und Palette

[English](README.md)

Dieser Fall verwendet die installierte OOP.LIB, den CTGR-Fenstertreiber und den DOS-Linkaufbau von Plischka. Er vergleicht 163 Ergebniszeilen, die Compilerdiagnosen und den Programmstatus. [Prüfprogramm](CHECK.PRG) · [DOS-Ausgabe](erwartet/RESULT.TXT)

| Bereich | Geprüftes Verhalten |
| --- | --- |
| System | `System()` erzeugt eine leere Instanz. `MakeSystem()` initialisiert das öffentliche `oSystem` mit Farb-, Paletten-, Menüfarben- und Einstellungsobjekten. Ein erneuter Aufruf erhält den Supervisor-Status und das geänderte Passwort. Der Vergleich prüft Aktivieren, Zurücksetzen und Passwortwechsel mit richtigen und falschen Werten. |
| Einstellungen | Die installierte Bibliothek erfasst 38 SET-Optionen. Der Vergleich erfasst jeden aktuellen und gesicherten Wert, den Schreibschutz von `SaveField`, die Vorgaben für Datumsformat, Cursor und Eingabe, die Mindestgröße des Tastaturpuffers und die Wiederherstellung von `SET WRAP`. |
| Farben | `Colors():Default()` setzt fünf Farbfelder und `MenuColors():Default()` neun. `Save()`, `Set()` und `Restore()` arbeiten mit der Bildschirmfarbe. `Invert()` hinterlässt im DOS-Lauf eine Farbangabe mit Wert `NIL` und fünf leere Felder. `SwapColors()`, `BlinkColors()` und `KantenFarbe()` werden mit fehlenden, einfachen und zusammengesetzten Farbangaben geprüft. |
| VGA und Rahmen | Die 16 RGB-Vorgaben der Palette werden als Hexwerte ausgegeben. Ein Register wird geändert, die Palette angewendet und die RGB-Kanäle zurückgelesen. Für `RG+/RG`, `GB/BR` und `BR/GB` werden die Attribute aus `ColorToN()`, `ColorWin()` und `SAY` verglichen. Für `Kante()` werden alle Zeichen und Farbattribute eines einfachen und eines doppelten Rahmens samt Inhalt verglichen. |

Für die Anwendungswirkung erzeugt das Programm ein echtes Clipper-Menü. Nach einem Pfeiltastendruck liefert es abhängig von der aktuellen WRAP-Einstellung Eintrag 1 oder 2. Nach dem Wiederherstellen der Einstellungen wechselt die Datumsausgabe von `31.01.96` auf `01/31/96`. Die SET-Optionen 21 und 22 leiten Konsolenausgaben in eine zusätzliche Datei, einschließlich des DOS-Zeilenumbruchs und des Anhängens an eine bestehende PRN-Datei. Ein erneutes `RefreshSets()` öffnet die gewählte Datei erneut und überschreibt ihren bisherigen Inhalt.

Der Test prüft ebenfalls die Übergabe per Referenz sowie Clipper-Fehler bei ungültigen Argumenten, leeren Instanzen und einem Zugriff auf den Supervisor-Status vor `MakeSystem()`. Der protokollierte Fehler allein erfasst keine Veränderungen am Bildschirm auf diesen Fehlerpfaden.

Gespeicherten Vergleich mit `python3 referenz/programm.py fall153` starten. Ein neuer Lauf mit CA-Clipper verwendet `python3 referenz/programm.py --dos fall153` und die OOP-Referenzinstallation unter `OOP_ROOT`. [Referenzumgebung](../fall148/README.de.md)
