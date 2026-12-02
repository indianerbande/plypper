# Fall 93 – Sichtbare `GET … LISTBOX`

[English](README.en.md)

Der Referenzlauf nutzt CA-Clipper 5.3 Intl. und bindet die Bibliothek
`LLIBG.LIB` für das Listen-Steuerelement. Er vergleicht die gebundenen
Werte, `UPDATED()`, `LASTKEY()`, die Cursorposition und je 65 VGA-Zellen
vor, während und nach dem `READ`. Die Liste wird bei Bedarf vertikal
gescrollt. F1 protokolliert den Fokuszustand, ohne das Formular zu verlassen.

```sh
python3 referenz/programm.py --dos fall93
python3 referenz/fall93.py --dos
```

| Folge | Verhalten in CA-Clipper und Plypper |
| --- | --- |
| Pfeil ab und auf | Die Markierung wechselt, der sichtbare Ausschnitt folgt der Auswahl. |
| Anfangsbuchstabe | Wiederholtes Drücken durchsucht die passenden Einträge und läuft nach dem Ende zum Anfang um. |
| Enter | Die Auswahl wird übernommen. `VALID` kann das Verlassen des Feldes verhindern. |
| Esc | Die Auswahl wird übernommen. `VALID` wird übersprungen und `UPDATED()` behält seinen bisherigen Wert. |
| Tab | Der Fokus wechselt zum nächsten GET, wenn dessen `WHEN` den Wechsel erlaubt. |
| Bild auf, Bild ab, Strg+Ende | Beenden das `READ` nach erfolgreicher Validierung. |

Neben numerischen Positionen prüft der Lauf Zeichenwerte mit und ohne
separate Anzeigetexte, eine leere Liste mit Fehler 1132, die abgeschnittene
Ausgabe von Text und Beschriftung, die Farbattribute, ein übersprungenes
Feld, eine abgelehnte Validierung und den Wechsel in ein Textfeld.
Der [CA-Clipper-Referenzeintrag](https://www.itlnet.net/programming/program/reference/c53g01c/ngb388e.html)
beschreibt die weiteren Optionen des Originals.

Für die drei Einzeltastenfolgen nutzt Plypper dieselbe Projektdatei in
der CLI und am Textpanel-Protokoll. Zum manuellen Nachvollziehen in der
IDE `CHECK.PRG` und `plypper.project.json` in einen Arbeitsordner kopieren,
dort eine leere `LIVE.TXT` anlegen und mit Strg+F9 starten.

| Folge | Eingaben |
| --- | --- |
| Scrollen | F1, Ab, F1, Ab, F1, Enter |
| Esc | Ab, Esc |
| Feldwechsel | Ab, Tab, Z, Enter |

Nach jeder Folge mit Enter zum nächsten Fall wechseln.
