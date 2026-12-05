# Fall 224 · EXTEND.LIB · Farbpaare und Standardpaletten

[English](README.md) · [Stand der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test vergleicht alle 14 Exporte des Moduls `_COLOR` aus `EXTEND.LIB` von CA-Clipper 5.3. Ein frischer DOS-Lauf gleicht die Linker-Map mit dem [OMF-Exportverzeichnis](../fall219/erwartet/EXPORTS.TXT) ab. Die Langnamen wie `ApplyDefault()` und `MenuDefColor()` und ihre auf zehn Zeichen gekürzten Linkernamen sind in Plypper aufrufbar.

| Funktionen | Geprüftes Verhalten |
| --- | --- |
| `GetClrFore()`, `GetClrBack()` | Teilen am ersten `/` und bewahren Leerzeichen. |
| `GetClrPair()`, `GetPairLen()`, `GetPairPos()`, `SetClrPair()` | Lesen und ersetzen kommagetrennte Farbpaare. Paarindizes und Bytepositionen zählen ab 1. Leere und abschließende Paare bleiben erhalten. |
| `ApplyDefault()` | Ergänzt fehlende Vorder- oder Hintergrundfarben für bis zu acht Paare. Numerische Standardwerte 1 bis 5 adressieren die Systempalette. |
| `ButtnDefColor()`, `CheckDefColor()`, `ComboDefColor()`, `ListBDefColor()`, `MenuDefColor()`, `RadGrDefColor()`, `RadItDefColor()` | Ergänzen die Standardfarben der jeweiligen Dialogelemente. Die Vorgaben unterscheiden sich zwischen Startpalette und geänderter Systempalette. |

Der Test prüft auch Farbbytes auf dem Textbildschirm, helle und blinkende Farben, zusätzliche Systemfarbpaare und die Argumentfehler des DOS-Originals. Die Funktionen liefern Farbspezifikationen für die Dialogelemente.

`python3 referenz/programm.py fall224` vergleicht mit den aufgezeichneten Ergebnissen. Mit `--dos` wird der Vergleich gegen das Original wiederholt.
