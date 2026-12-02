# Mit Flipper ein VGA-Muster zeichnen

[English](flipper-vga.md)

Das Beispiel zeichnet einen hellen Rahmen um eine zweifarbige Fläche, setzt darin einen einzelnen Pixel und zeigt dessen Farbindex nach dem Wechsel zurück in den Textmodus an. [Quelltext](../../beispiele/flipper/palette.prg) · [Projektdatei](../../beispiele/flipper/plypper.project.json)

## In der IDE starten

1. Die [Plypper-IDE starten](../../README.de.md#desktop-ide) und `beispiele/flipper` als Projektordner öffnen.
2. **Project → Build and Run** ausführen. In **Clipper Text** erscheint eine 640 × 480 Pixel große Grafikfläche mit einem gemusterten Rechteck. Die Palette färbt den Index 3 türkis.
3. In das Ausgabefenster klicken und Esc drücken. Im Textraster erscheint `Farbindex: 12`.

## Aus der CLI prüfen

`--text-panel` liefert JSON-Zeilen. Die folgende Eingabe schickt Esc, sobald das Programm auf ein Ereignis wartet. Der Grafikzustand enthält Auflösung, Palette und Pixel. Die letzte Zeile beschreibt wieder den Textbildschirm.

```sh
python -m plypper compile --project beispiele/flipper/plypper.project.json
printf '"esc"\n' | python -m plypper run --text-panel --project beispiele/flipper/plypper.project.json
```

`FLIP_INIT()`, `GRAPHMODE(4)` und `FSCREEN()` richten die Grafikfläche ein. `PAT_EDFILL()` definiert acht Zeilen eines wiederholbaren 8 × 8-Musters. `PAT_SETFIL(2)` wählt es für `FBOX()`. `FPSET(48, 36, 12)` setzt einen Pixel an der angegebenen Position. `FPOINT(48, 36)` liest dessen Farbindex. `KEY_PRESS()` wartet auf ein Ereignis. Für eine Taste liefert die Funktion 2, und `KP_ASCII()` liefert bei Esc den Code 27.

Setze `PAT_SETFIL(0)`, um beim nächsten Lauf nur den Rahmen und den einzelnen Pixel zu sehen. Für Programme, die Koordinaten und Farben direkt auswerten, sind die logischen Pixelkoordinaten unabhängig von der Fenstergröße. [Flipper-Referenz](../referenz/flipper.de.md) · [Textpanel-Protokoll](../textbildschirm.de.md#flipper-grafik)
