# Fall 92 – Text und Memofelder mit MEMOEDIT()

[English](README.en.md)

Das Prüfprogramm öffnet einen Text aus einem DBF-Memofeld,
speichert eine Änderung und verwirft eine zweite. Es öffnet die
DBF erneut und prüft den gespeicherten Wert.

Die 42 gepufferten Folgen vergleichen Rückgabewert, Tastencode,
Cursor und je 66 VGA-Zellen mit CA-Clipper 5.3 Intl. Sie prüfen
unter anderem Lese- und Anzeigemodus, harte und weiche Umbrüche,
Tabulatoren, Einfügen und Überschreiben, Löschbefehle und
Startpositionen. Die Benutzerfunktion protokolliert
`ME_INIT`, `ME_IDLE`, `ME_UNKEY` und `ME_UNKEYX` mit den
jeweiligen Positionen. Die Folge mit sichtbarer Einfügeanzeige
vergleicht zusätzlich 20 VGA-Zellen der Statuszeile.

```sh
python3 referenz/programm.py --dos fall92
python3 referenz/fall92.py --dos
```

Für den Textpanel-Test `CHECK.PRG` und `plypper.project.json` in
einen Arbeitsordner kopieren, eine leere `LIVE.TXT` anlegen,
den Ordner in Theia öffnen und Strg+F9 drücken. Nach jedem Ergebnis
führt Enter weiter.

| Folge | Eingaben | Ergebnis |
| --- | --- | --- |
| Save memo | Ende, !, Strg+W | `First note!` wird gespeichert. |
| Discard memo | X, Esc | Der letzte gespeicherte Text bleibt erhalten. |
| Browse memo | Ab, Ab, X, Esc | Die letzten drei Zeilen werden angezeigt. |
| Callback memo | Alt+M, F1, X, F1, Strg+W | Alt+M wird ignoriert. Die F1-Rückrufe springen zuerst wortweise und dann ans Ende des Fensters. |

Alle vier Folgen liefern in der CLI und im Windows-Theia-Textpanel
dieselben Rückrufprotokolle, Ergebnisdateien und VGA-Zellen wie CA-Clipper.
