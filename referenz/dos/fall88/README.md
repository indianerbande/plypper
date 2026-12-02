# Fall 88 – Benutzerfunktion in ACHOICE()

[English](README.en.md)

Das siebte Argument ist der Name einer Benutzerfunktion. Sie erhält den
Modus, die einsbasierte Listenposition und die nullbasierte Fensterzeile.
`LASTKEY()` liefert den Tastencode. Die Konstanten stehen in `ACHOICE.CH`.

| Modus | Im Referenzlauf beobachtet |
| --- | --- |
| `AC_IDLE` (0) | Nach Navigation bei leerem Tastaturpuffer. Vor der ersten Taste erfolgt kein Leerlauf-Rückruf. |
| `AC_HITTOP` (1) | Auf am ersten auswählbaren Eintrag. |
| `AC_HITBOTTOM` (2) | Ab am letzten auswählbaren Eintrag. |
| `AC_EXCEPT` (3) | Unter anderem bei Buchstaben, Enter, Esc, Pos1, Ende und den seitlichen Pfeiltasten. |
| `AC_NOITEM` (4) | Einmal bei einer vollständig gesperrten Liste oder wenn Neuzeichnen alle Einträge sperrt. Eine leere Liste endet ohne Aufruf. |

`AC_ABORT` (0) liefert `0`, `AC_SELECT` (1) liefert die aktuelle
Listenposition, `AC_CONT` (2) wartet auf weitere Tasten und `AC_GOTO` (3)
sucht den nächsten auswählbaren Eintrag zum Anfangsbuchstaben.
`AC_REDRAW` (4) liest die Einträge und Freigaben neu und zeichnet die Liste.
Bei `AC_NOITEM` bleibt die Rückgabe `0`, auch wenn die Benutzerfunktion
einen Eintrag freigibt und `AC_REDRAW` zurückgibt. Im Versuch mit dem
unbekannten numerischen Rückgabewert `9` lief das Menü weiter, `NIL`
beendete es und `1.8` wählte den aktuellen Eintrag.

Die 23 gepufferten Folgen erfassen 38 Aufrufe. Die drei Einzeltastenfolgen
erfassen weitere 13 Aufrufe. Das Protokoll erfasst auch Cursorposition,
sichtbare Farbe beim Aufruf, je 48 VGA-Zellen nach der Rückkehr und den
Programmstatus. Die Sollwerte stammen aus CA-Clipper 5.3 Intl.

```sh
python3 referenz/programm.py fall88
python3 referenz/programm.py --dos fall88
python3 referenz/fall88.py
python3 referenz/fall88.py --dos
```

Für den Test im Clipper-Textpanel `CHECK.PRG` und `plypper.project.json` in
einen Arbeitsordner kopieren, dort eine leere `LIVE.TXT` anlegen, den
Ordner in Theia öffnen und `Strg+F9` drücken. Nach dem angezeigten Ergebnis
führt Enter zur nächsten Folge.

| Folge | Tasten | Rückgabe |
| --- | --- | ---: |
| Navigation | Auf, Ab, a, a, Enter | 7 |
| Cancel | Bild ab, Pos1, Esc | 0 |
| Redraw | r, Ab, Enter | 2 |

In der Windows-Theia-IDE stimmten alle drei Folgen bei Callback-Protokoll,
Rückgabe, Cursor und VGA-Zellen mit CA-Clipper überein. Die IDE meldete den
für das Prüfprogramm erwarteten Exit-Status 7.
