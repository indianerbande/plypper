# Fall 89 – Datensatzauswahl mit DBEDIT()

[English](README.md)

Das Projekt legt eine Artikeltabelle mit 18 Datensätzen und eine leere DBF
an. Die Artikel haben Zeichen-, Zahlen-, logische und Datumsfelder. Die
Prüffolgen verwenden die physische Reihenfolge und einen NTX-Index. In der
Indexfolge sind gelöschte Datensätze ausgeblendet und Artikel mit einem
Bestand unter sechs ausgefiltert.

CA-Clipper 5.3 Intl. liefert in diesem Profil bei Enter und Esc `.T.` und
lässt den Zeiger am zuletzt sichtbaren Datensatz. `LASTKEY()` unterscheidet
Auswahl und Abbruch. Geprüft wurden Zeilen- und Spaltenwechsel, Bildtasten,
Pos1 und Ende, Strg-Navigation, Spaltenverschiebung in einem schmalen
Fenster und Teilseiten an den Tabellengrenzen. Erfasst sind außerdem eine
leere Tabelle, ein Filter ohne Treffer und ein Spaltenausdruck mit eigenen
Überschriften und Trennzeichen. Ohne offene Tabelle meldet Clipper
`DBCMD/2001` für `DBGOBOTTOM`.

Die Protokolle vergleichen Rückgabewert, Datensatznummer und Artikelcode,
Tastencode, Cursor, `BOF()`/`EOF()` und die Zeichen und Farbattribute des
Tabellenausschnitts. Die Prüfung vergleicht bei den gepufferten Tasten auch
die DBF-Felddefinitionen und den gespeicherten Datensatzinhalt. Der
Vergleich umfasst 36 Zeilen aus den gepufferten Tests und drei Folgen mit
Einzeltasten.

```sh
python3 referenz/programm.py fall89
python3 referenz/programm.py --dos fall89
python3 referenz/fall89.py
python3 referenz/fall89.py --dos
```

Für den Test im Clipper-Textpanel `CHECK.PRG` und `plypper.project.json` in
einen Arbeitsordner kopieren, dort eine leere `LIVE.TXT` anlegen, den Ordner
in Theia öffnen und `Strg+F9` drücken. Nach dem angezeigten Ergebnis führt
Enter zur nächsten Folge.

| Folge | Tasten | Datensatz nach Rückkehr |
| --- | --- | --- |
| Choose stock | Ab, Ab, Rechts, Bild ab, Enter | 7 (`K12`) |
| Cancel index | Bild ab, Ab, Esc | 12 (`K 7`) |
| Other columns | Rechts, Strg+Rechts, Strg+Rechts, Rechts, Enter | 12 (`K 7`) |

Im Windows-Theia-Textpanel stimmten die drei Einzeltastenfolgen einschließlich
der VGA-Zellen und Ergebnisdatei mit CA-Clipper überein. Das Prüfprogramm
endete mit dem erwarteten Status 7.

Die Benutzerfunktion ist in [Fall 90](../fall90/README.de.md) abgenommen.
Picture-Formate, Kopf- und Fußzeilen sowie Trennzeichen sind in [Fall 91](../fall91/README.de.md) abgenommen.
