# Fall 04 – TBrowse

[English](README.en.md)

[BROWSE.PRG](BROWSE.PRG) verwendet `TBrowseDB()` und zwei `TBColumnNew()`-Spalten für `CODE` und `PAYLOAD`. Die Tabelle wird aus dem [DOS-Dateipaar von Fall 02](../fall02/erwartet) im Lesemodus mit aktivem NTX-Index geöffnet. Der Browse zeigt fünf Datenzeilen. Pfeiltasten bewegen die Auswahl, Bild auf und Bild ab blättern. Pos1 springt zum Tabellenanfang, Ende zum Tabellenende. Enter wählt den aktuellen physischen Datensatz, Escape beendet den Browse ohne Auswahl. [CA-Clipper-5.3-Referenz für TBrowse](https://harbour.github.io/ng/c53g01c/ng15a315.html)

| Folge | Beobachtung in Clipper und plypper |
| --- | --- |
| Auswahl | Zwei Schritte abwärts gehen über den zweiten `ALFA`-Eintrag zu `ALFAZ`. Rechts und links wechseln die Spalte. Enter wählt Datensatz 5 und Nutzwert 104. |
| Scrollen | Beim Verlassen der fünften sichtbaren Zeile scrollt das Fenster. Nach sechs Schritten abwärts und einem aufwärts wird `ITEM02` in Datensatz 43 gewählt. |
| Seiten | Bild ab und Bild auf verschieben das Fenster um fünf Zeilen und halten die Cursorzeile, solange Platz dafür ist. Der Lauf wählt `ITEM03` in Datensatz 42. |
| Seitenanfang | Bild auf scrollt bis zum ersten Fenster und hält die Cursorzeile. Der Lauf wählt `ITEM01` in Datensatz 44. |
| Seitenende | Das letzte Fenster beginnt bei `ITEM36` und endet bei `ÄRGER`. Beim Zurückblättern behält der Cursor seine Zeile. Gewählt wird `ITEM34` in Datensatz 11. |
| Grenzen | Navigation über Anfang und Ende setzt `HitTop` bzw. `HitBottom`. Pos1 und Ende setzen das Fenster an die jeweilige Grenze. Escape schreibt `cancel`. |
| Tabellenende | Ende zeigt `ÄRGER` in der letzten sichtbaren Zeile. Ein Schritt aufwärts und Enter wählen `ZEBRA` in Datensatz 1. |

## Abnahme

Vom Projektstamm aus starten.

```sh
python3 referenz/fall04.py
```

Der Test kompiliert dieselbe Quelle mit Clipper und plypper. Beide erhalten Kopien der DBF und NTX aus Fall 02 sowie die Folgen aus [tasten.json](tasten.json). Die Tasten gelangen unter DOS in den BIOS-Puffer und in plypper über den Standardeingang zu `INKEY(0)`. Am 21. November 2026 waren alle sieben Protokolle bytegleich. Verglichen werden nach jedem Navigationsschritt der aktuelle Datensatz, die sichtbaren Zeichen, die Cursorposition, das Farbattribut der Auswahlzelle und beide Grenzmarkierungen. Der Test prüft auch die Dateiinhalte nach den Lesevorgängen. [DOS-Aufzeichnungen](erwartet)

## Interaktiv starten

Vom Projektstamm aus in einem Terminal auf macOS oder Linux.

```sh
projekt="$PWD"
lauf=$(mktemp -d)
cp referenz/dos/fall02/erwartet/ITEMS.DBF referenz/dos/fall02/erwartet/ITEMS.NTX "$lauf/"
python3 -m plypper compile -o "$lauf/BROWSE.ply" referenz/dos/fall04/BROWSE.PRG
(cd "$lauf" && PYTHONPATH="$projekt" python3 -m plypper run BROWSE.ply)
```

Die aktuelle Zelle wird invers dargestellt. Die Auswahl oder der Abbruch steht anschließend in `RESULT.TXT` im Laufordner.
