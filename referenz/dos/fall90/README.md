# Fall 90 – Benutzerfunktion in DBEDIT()

[English](README.en.md)

Das sechste Argument von `DBEDIT()` benennt die Benutzerfunktion. Sie
erhält den Modus und die einsbasierte Spaltennummer. Für Tastenausnahmen
liefert `LASTKEY()` den Tastencode. Die Konstanten stehen in `DBEDIT.CH`.

| Modus | Im Referenzlauf beobachtet |
| --- | --- |
| `DE_IDLE` (0) | Beim Einstieg, nach Navigation oder nach Aktualisierung, sobald keine Taste mehr im Puffer liegt. |
| `DE_HITTOP` (1) | Auf am ersten sichtbaren Datensatz, wenn der Puffer danach leer ist. |
| `DE_HITBOTTOM` (2) | Ab am letzten sichtbaren Datensatz, wenn der Puffer danach leer ist. |
| `DE_EMPTY` (3) | Leerlauf bei leerer DBF. Gepufferte Tasten werden zuerst verarbeitet. |
| `DE_EXCEPT` (4) | Für unbehandelte Tasten einschließlich Enter und Esc. |

`DE_ABORT` (0) beendet `DBEDIT()` mit `.T.`. `DE_CONT` (1) setzt die
Navigation fort. `DE_REFRESH` (2) liest die sichtbaren Daten neu und
meldet bei leerem Puffer wieder den aktuellen Leerlaufmodus. Ein Sprung
im Rückruf wie `GO 9` setzt bei der Fortsetzung den Ausschnitt am neuen
Datensatz an. Bei `DE_ABORT` bleibt der bestehende Ausschnitt sichtbar,
auch wenn der Rückruf den Datensatzzeiger verschoben hat. Im Referenzlauf
ließen auch `NIL`, `9`, `0.8` und `1.8` das Menü weiterlaufen.

Die 26 gepufferten Fälle mit 43 Rückrufen und die drei Einzeltastenfolgen
mit 15 Rückrufen stammen aus CA-Clipper 5.3 Intl. Das Protokoll erfasst
Modus, Spalte, Tastencode, Datensatzposition, Cursor, Farbattribut und
`BOF()`/`EOF()`. Bei der Rückkehr werden jeweils 222 VGA-Zellen verglichen.
Der gepufferte Vergleich prüft zusätzlich Felddefinitionen und Inhalt
beider DBF-Dateien, einschließlich geänderter und angehängter Datensätze.

```sh
python3 referenz/programm.py fall90
python3 referenz/programm.py --dos fall90
python3 referenz/fall90.py
python3 referenz/fall90.py --dos
```

Für den Textpanel-Test `CHECK.PRG` und `plypper.project.json` in einen
Arbeitsordner kopieren, eine leere `LIVE.TXT` anlegen, den Ordner in Theia
öffnen und `Strg+F9` drücken. Nach dem Ergebnis führt Enter zur nächsten
Folge.

| Folge | Eingaben | Beobachtung |
| --- | --- | --- |
| Choose column | Ab, Rechts, Enter | Datensatz 2, Spalte 2 beim Rückruf |
| Refresh stock | Rechts, Rechts, r, Ab, Esc | Bestand 99,5 nach Aktualisierung sichtbar, Datensatz 4 beim Abbruch |
| Fill empty | r, Enter | Die leere DBF enthält anschließend den sichtbaren Datensatz `NEW` |

Im Windows-Theia-Textpanel stimmen die drei Folgen bei Rückrufprotokoll,
Ergebnisdatei und VGA-Zellen mit CA-Clipper überein. Der neue Bestand und
der angehängte Satz sind auch nach Programmende in den DBF-Dateien vorhanden.
