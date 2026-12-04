# Fall 156 · Bildschirm und Menüs der RCOOP.LIB

[English](README.md)

Das Prüfprogramm bindet beim DOS-Link zuerst die installierte RCOOP.LIB ein, anschließend Clipper, Clipper Tools und SuperClass. Plypper führt dasselbe Programm im Bibliotheksprofil `rcoop` aus. Der Vergleich ruft alle 24 Linkernamen der Module SCREEN und MENU auf, darunter die elf Modulprozeduren. [Prüfprogramm](CHECK.PRG) · [Linkerdatei](programm.lnk)

| Bereich | DOS-Vergleich |
| --- | --- |
| Farben | `ColorItem` und `ColorSet` speichern Vordergrund, Hintergrund und Attribute. Das Programm übergibt Farben als Zeichenketten und als Objekte. `ColorPalette` und `RGB` lesen die 16 Register, setzen die Standardpalette, ändern ein Register und lesen seine drei VGA-Farbwerte zurück. |
| Desktop und Fenster | Das Programm zeigt einen Desktop mit Kopf- und Fußzeile, blendet ihn mit `:KickDown()` aus und mit `:KickBack()` wieder ein. Es schreibt und scrollt Text in einem Fenster mit Titel, bewegt das Fenster bis an den Bildschirmrand und prüft nach dem Ausblenden den Hintergrund. Bei `Window:SetPos(1,8)` setzt DOS die Ausgabespalte auf 1. |
| Funktionstasten | `FKey` und `FKeys` speichern Beschreibungen mit sieben Zeichen, verknüpfen Tasten mit Codeblöcken und stellen die letzte Bildschirmzeile wieder her. Die Modulprozedur `_FKEYS()` zeigt eine Demo, liest die vorgelegte Taste und speichert die Tastenliste in einer vorhandenen Speichervariablen `oTest`. |
| Schaltflächen und Menüs | `Button` und `ButtonList` zeigen Tastenkürzel, Fokus und gedrückte Schaltflächen. `Prompt`, `PopUpMenu` und `Bar` werden mit markierten und gesperrten Einträgen, Meldungen, Groß- und Kleinschreibung, Kopf- und Fußzeilen, Untermenüs, Codeblöcken sowie Abbruch über Escape geprüft. |

Die Sollwerte umfassen 84 Ausgabezeilen und zwölf vollständige VGA-Aufnahmen mit jeweils 80×25 Zeichen und Farbattributen. Das Programm prüft auch die Clipper-Fehlercodes bei einer uninitialisierten Farbe, leeren Menüs, einem ungültigen Palettenindex und einem Fenster ohne Titel. [DOS-Protokoll](erwartet/RESULT.TXT) · [VGA-Aufnahmen](erwartet/SCREENS.BIN)

Den gespeicherten Vergleich mit `python3 referenz/programm.py fall156` ausführen. Für einen frischen DOS-Lauf `RCOOP_ROOT` auf die Installation mit den Originalbibliotheken und Headern setzen und `python3 referenz/programm.py --dos fall156` starten.
