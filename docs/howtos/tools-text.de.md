# Eine Teileliste mit Clipper Tools aufbereiten

[English](tools-text.md)

Eine Teileliste enthält pro Zeile eine dezimale Teilenummer, einen Namen und einen Preis. Der senkrechte Strich trennt die Felder. Das Beispiel verarbeitet `02|Joystick|19.90` und formatiert die Nummer als vierstellige Hex-Kennung. [Vollständiger Quelltext](../../beispiele/tools/teile.prg)

```sh
python -m plypper compile -w -o teile.ply beispiele/tools/teile.prg
python -m plypper run teile.ply
```

```text
0002 Joystick 19.90
Zweiter Trenner: 12
Binaerdaten als Hex: 00FF
```

1. `Token(cListe, "|", 1)` liest das erste Feld. Verwende für Name und Preis die Positionen 2 und 3. `TOKEN()` zählt ab 1.
2. `CToN(cCode, 10)` liest die Dezimalnummer. `NToC(nNummer, 16)` liefert ihre Darstellung zur Basis 16.
3. `PadLeft(cHex, 4, "0")` füllt von links mit Nullen auf. `AtNum("|", cListe, 2)` liefert die Zeichenposition des zweiten Trenners.
4. `HexToStr(Chr(0) + Chr(255))` stellt zwei CP437-Bytes als Hex-Paare dar. So werden auch Steuerzeichen im Text sichtbar.

Ändere die Teilenummer auf `31`. Nach erneutem Kompilieren beginnt die Ausgabe mit `001F`. Für Dateien mit leeren Feldern, Anführungszeichen oder eingebetteten Trennzeichen prüfe das Format vor der Übernahme. Einzelne `TOKEN()`-Aufrufe zerlegen nach Trennzeichen. Der DBF-Import verarbeitet separat die dokumentierten `DELIMITED`-Varianten. [Tools-Referenz](../referenz/clipper-tools.de.md) · [Dateiimport](../formate.de.md#dbf-importieren-und-exportieren)
