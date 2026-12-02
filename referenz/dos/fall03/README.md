# Fall 03 – GET und READ

[English](README.en.md)

Am 21. November 2026 mit CA-Clipper 5.3 Intl. und dem mitgelieferten Blinker unter DOSBox-X gemessen. [MASK.PRG](MASK.PRG) zeigt eine Artikelmaske mit einem sechsstelligen Namensfeld (`PICTURE "@!"`) und einem zweistelligen Code (`PICTURE "99"`, Vorgabe `12`). `VALID` verlangt einen Namen und einen Code größer als zehn. `SET CONFIRM ON` lässt ein volles Feld auf die Bestätigung warten.

| Tastenfolge | Beobachtung in Clipper und plypper |
| --- | --- |
| `l e x`, Rücktaste, `o`, Enter, `4 2`, Enter | `LEO` und `42` werden übernommen. |
| `l e x`, Pfeil links, `o`, Enter, `4 2`, Enter | Der Cursor setzt das `o` an Stelle des `x`. Das Ergebnis ist erneut `LEO` und `42`. |
| Enter, `a d a`, Tab, `0 5`, Enter, `2 7`, Enter | `VALID` lehnt den leeren Namen und den Code `5` ab. Die Eingabe bleibt jeweils im selben Feld. Tab übernimmt `ADA`, und die Wiederholung übernimmt `27`. |
| `z o`, Escape | Der Name bleibt leer, der Code bleibt `12`. `VALID` wird übersprungen. `UPDATED()` ist falsch. |
| `a d a`, Enter, `4`, Escape | Der bestätigte Name `ADA` bleibt. Der aktive Code fällt auf `12` zurück. `UPDATED()` ist wahr. |
| `a d a`, Enter, `0 5`, Enter, Escape | `VALID` lehnt `5` ab. Escape stellt den Code `12` wieder her und behält `ADA`. |

`LASTKEY()` meldet nach Abschluss mit Enter `13` und nach Escape `27`. Beim Wechsel des Namensfelds per Tab sieht der Validator `9`.

## Abnahme

Vom Projektstamm aus starten.

```sh
python3 referenz/fall03.py
```

Der Test baut die Maske frisch unter DOS und in plypper. Die sechs Folgen aus [tasten.json](tasten.json) werden im DOS-Lauf in den BIOS-Tastaturpuffer und im plypper-Lauf über den Standardeingang eingespeist. Die DOS-Seite nutzt einen kleinen, für den Lauf erzeugten COM-Helfer mit der BIOS-Funktion `INT 16h/AH=05h`. Auf beiden Seiten verarbeitet anschließend die jeweilige `READ`-Runtime dieselben Tasten.

Alle sechs Ergebnisdateien sind bytegleich. Sie enthalten die Reihenfolge der Prüffunktionsaufrufe, deren Kandidatenwerte und Rückgaben, `LASTKEY()`, `UPDATED()`, die Endwerte und drei Zeilen Bildschirmtext vor und nach dem Lesen. Die [DOS-Aufzeichnungen](erwartet) bewahren die Zeilenenden und Feldauffüllung.

## Interaktiv starten

Vom Projektstamm aus in einem Terminal auf macOS oder Linux.

```sh
projekt="$PWD"
lauf=$(mktemp -d)
python3 -m plypper compile -o "$lauf/MASK.ply" referenz/dos/fall03/MASK.PRG
(cd "$lauf" && PYTHONPATH="$projekt" python3 -m plypper run MASK.ply)
```

Die Maske wird an ihren Zeilen- und Spaltenpositionen angezeigt. Das Ergebnisprotokoll liegt anschließend als `RESULT.TXT` im Laufordner.
