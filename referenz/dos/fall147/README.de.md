# Fall 147 — Dateien und Verzeichnisauswahl mit TPC.LIB

[English](README.md)

Das DOS-Original prüft Dateisignaturen bei widersprüchlicher Endung, alle erkannten Endungen, fehlende Dateien, das Anlegen von Verzeichnissen, Suchmasken und die Darstellung mit acht Stellen für den Dateinamen. Es setzt Pfade aus einem CP437-Verzeichnisbaum zusammen und durchsucht ein Verzeichnis rekursiv. Der Datenbanktest wertet einen Feldausdruck in einem zweiten Arbeitsbereich aus und prüft Alias und Satznummer des Aufrufers.

Beide Dateidialoge laufen unter DOS. Der Fall prüft Auswahl und Abbruch, die Rückgabe von `GETFILE()` bei einer Maske ohne Treffer, die von `FSELDATACF()` angezeigten Namen und Pfade, seine Rückgabecodes und die Fortschrittsanzeige. Für `FILESELECT()` sendet `KEYSEC()` nach dem Öffnen des Dialogs Eingabe und Escape.

| Aufruf | Verhalten |
| --- | --- |
| `ISDBF(Datei)`, `KINDOFFILE(Datei)` | Prüfen zuerst die Binärsignatur. Eine Textdatei mit der Endung `.EXE` gilt als ausführbar. Eine Datei mit dem ersten Byte 131 gilt unabhängig von der Endung als DBASEMEMO. Bei Endungen zählt die Groß- und Kleinschreibung. |
| `PATHVALID(Pfad[, anlegen])` | Prüft das Verzeichnis und legt auf Wunsch fehlende Verzeichnisse an. Relative Angaben beginnen in Plypper im Arbeitsverzeichnis des Programms. Bei einem Fehler liefert die Funktion falsch und behält das aktuelle Verzeichnis bei. |
| `PICKFIELD(Satz, Ausdruck[, Alias])` | Wertet einen Clipper-Ausdruck auf dem angegebenen Satz aus. Ohne geöffnete Tabelle ist das Ergebnis NIL. |
| `GETFILE([oben,links,unten,rechts,Maske])` | Öffnet die kompakte Datei- und Verzeichnisauswahl. Die Auswahl liefert den vollständigen Pfad, Escape liefert `"*"`, eine Suchmaske ohne Treffer liefert `"?"`. |
| `FILESELECT([Maske])` | Zeigt Dateien, Verzeichnisse und Laufwerke. Links und Rechts wechseln die Liste, Eingabe wählt einen Eintrag. Escape liefert die leere Zeichenfolge. |
| `LAUFWERKE()`, `GETMEDIA()` | Liefern die verfügbaren DOS-Laufwerksbuchstaben als Zeichenfolge bzw. die auswählbaren Laufwerke als Array. Auf Hosts ohne Laufwerksbuchstaben ist die Liste auswählbarer Laufwerke leer. |
| `GETFILES([Verzeichnis,Maske])` | Hängt die Maske an das Verzeichnis an. Bei ausdrücklicher Verzeichnisangabe das abschließende Trennzeichen mitgeben. Namen ohne Punkt erscheinen nach acht Leerzeichen und einem Punkt. |
| `GETPATHES([Wurzel])`, `WHOLEPATH(Baum,Position)` | Lesen den Verzeichnisbaum und bilden aus einer ab eins gezählten Zeile den Pfad mit abschließendem Trennzeichen. Der Standardbaum beginnt in Plypper im Arbeitsverzeichnis des Programms. Eine Windows-Angabe mit Laufwerksbuchstaben wählt das Stammverzeichnis des Laufwerks. |
| `SCANPATH(Verzeichnis[,Einrückung,Verbinder])`, `LOOKING4(Pfad,Zeile)`, `FSELDATACF(Modus,Eintrag,Zeile)` | Der Scanner ergänzt das `PRIVATE PATHLIST` des Aufrufers. Die Rückruffunktion verwendet `PRIVATE DATEIEN` und `_PFAD`. |

Plypper liefert vorhandene Hostpfade mit den tatsächlichen Dateinamen einschließlich Leerzeichen und langen Namen. Der Baum überspringt symbolische Links. Verzeichnisreihenfolge und verfügbare Laufwerke richten sich nach dem Host. Der zusätzliche Hosttest bedient beide Dialoge mit gepufferten Tasten und prüft die Wiederherstellung des Bildschirms.

```sh
python3 referenz/programm.py fall147
python3 referenz/programm.py --dos fall147
python3 -m unittest discover -s tests -p test_tpc_files.py
```
