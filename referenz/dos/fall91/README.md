# Fall 91 – Spaltenformate in DBEDIT()

[English](README.en.md)

Die Artikeltabelle enthält Zeichenfelder, Preise und logische Werte.
Der Referenzlauf prüft Picture-Masken einschließlich Vorzeichen,
Dezimaltrennzeichen und Nullwerten, Datumsformate, mehrzeilige Kopf-
und Fußzeilen sowie gemeinsame und spaltenweise Trennzeichen.
Eine zweite Tabelle prüft den Platzhalter `<Memo>` bei gefüllten
und leeren Memofeldern.

Die 14 gepufferten Folgen vergleichen Rückgabewert, Datensatz,
Tastencode, Cursor und je 324 VGA-Zellen mit CA-Clipper 5.3 Intl.
Der Vergleich prüft auch Felddefinitionen und Datensätze der Artikeltabelle.

```sh
python3 referenz/programm.py --dos fall91
python3 referenz/fall91.py --dos
```

Für den Textpanel-Test `CHECK.PRG` und `plypper.project.json` in
einen Arbeitsordner kopieren, eine leere `LIVE.TXT` anlegen,
den Ordner in Theia öffnen und Strg+F9 drücken. Nach jedem Ergebnis
führt Enter weiter.

| Folge | Eingaben | Datensatz nach Rückkehr |
| --- | --- | --- |
| Mixed | Ab, Rechts, Enter | 2 |
| Shared | Bild ab, Esc | 4 |

Beide Folgen liefern in der CLI und im Windows-Theia-Textpanel
dieselben Ergebnisdateien und VGA-Zellen wie CA-Clipper.
