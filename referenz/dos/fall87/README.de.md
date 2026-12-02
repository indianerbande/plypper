# Fall 87 – Auswahllisten mit ACHOICE()

[English](README.md)

`ACHOICE()` zeigt eine Liste im Textfenster an und gibt die ursprüngliche,
einsbasierte Position der Auswahl zurück. Esc und die seitlichen Pfeiltasten
brechen mit `0` ab. Der Fall prüft Listen bis 120 Einträge, gesperrte Zeilen,
logische und makrobasierte Auswahllisten, Anfangsposition und Fensterzeile,
Pfeil- und Bildtasten, Pos1 und Ende mit und ohne Strg sowie Anfangsbuchstaben
mit Umlauf. Leere Listen, leere Einträge und die Begrenzung auf die
Fensterbreite sind ebenfalls erfasst. Der Rückruf an eine Benutzerfunktion
ist in [Fall 88](../fall88/README.de.md) abgenommen.

Die 36 gepufferten Folgen in `erwartet/RESULT.TXT` und die vier einzeln
zugespielten Folgen in `erwartet/EINZEL.TXT` stammen aus CA-Clipper 5.3 Intl.
Jede Zeile enthält den Rückgabewert, die Cursorposition, `LASTKEY()`, die
Cursorform sowie 70 VGA-Zellen aus Zeichen und Farbattribut. Exit-Status 7
bestätigt das Ende des Prüfprogramms. Die beiden Protokolle erfassen auch,
wann Clipper das sichtbare Fenster bei gepufferten Tasten neu zeichnet.

Vom Projektstamm aus ausführen.

```sh
python3 referenz/programm.py fall87
python3 referenz/programm.py --dos fall87
python3 referenz/fall87.py
python3 referenz/fall87.py --dos
```

Für denselben Einzeltastentest im Clipper-Textpanel `CHECK.PRG` und
`plypper.project.json` in einen Arbeitsordner kopieren, dort eine leere
`LIVE.TXT` anlegen, den Ordner in der IDE öffnen und `Strg+F9` drücken.
Nach jedem angezeigten Ergebnis mit Enter zur nächsten Folge wechseln.

| Folge | Tasten | Rückgabe |
| --- | --- | ---: |
| Skip locked | Ab, Ab, Enter | 4 |
| Page and select | Bild ab, Bild ab, Ab, Enter | 11 |
| End and abort | Ende, Auf, Esc | 0 |
| Window controls | Strg+Pos1, Strg+Ende, Strg+Bild auf, Strg+Bild ab, Enter | 17 |

In der Windows-Theia-IDE stimmten alle vier Folgen bei Rückgabe, Cursor und
VGA-Zellen mit CA-Clipper überein. Die IDE meldete Exit-Status 7.
