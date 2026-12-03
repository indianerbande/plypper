# Textbildschirm und Protokoll

[English](textbildschirm.md)

Plypper führt Clipper-Programme in seiner Python-Runtime aus. Die Runtime führt den Zustand des Textbildschirms in einem Zellraster. Theia zeichnet dieses Raster in einem eigenen Electron-Fenster auf ein HTML-Canvas. Ein eigenständiges Tk-Fenster und die Konsole greifen auf dasselbe Bildschirmmodell zu.

## Bildschirmmodell

`Terminal` verwaltet den Bildschirm. Jede Zelle enthält ein Zeichen und ein VGA-Attributbyte. Dazu kommen die nullbasierte Zeile und Spalte des Cursors sowie seine Form. `@ … SAY`, `GET`, `TBrowse`, `LISTBOX` und andere Bildschirmfunktionen arbeiten mit diesem Modell. Bei überlappenden Textfenstern setzt die Runtime den sichtbaren Bildschirm aus Grundfläche und Fensterflächen zusammen. [Bildschirmmodell](../plypper/terminal.py)

| Bits des VGA-Attributs | Bedeutung |
| --- | --- |
| 0–3 | Vordergrundfarbe aus der 16-Farben-Palette einschließlich Intensität |
| 4–6 | Hintergrundfarbe aus den ersten acht Palettenfarben |
| 7 | Blinkendes Vordergrundzeichen |

Die Maße werden als Spalten × Zeilen angegeben. Das Standardraster hat 80 × 25 Zellen. Plypper unterstützt 80 und 132 Spalten mit jeweils 25, 43 oder 50 Zeilen. Im PRG erwartet `SETMODE()` die Argumente in der Reihenfolge Zeilen, Spalten. Ein Wechsel in ein anderes gültiges Raster leert den Bildschirm. Eine Größenänderung im Tk-Fenster oder in der IDE ändert die Zellgröße in Pixeln. Die logischen Koordinaten und der Bildschirminhalt bleiben dabei erhalten.

## Anzeige in der IDE

Der Theia-Backenddienst startet `plypper run --project … --text-panel` als Kindprozess. Im JSON-Zeilenprotokoll liefert `stdout` pro Zeile einen vollständigen Bildschirmzustand. Über `stdin` erhält die Runtime Tasten als JSON-Zeichenketten und Rasterwechsel als Objekte wie `{"textMode":"132x50"}`. Das Ausgabefenster übersetzt Browserereignisse in Namen wie `down`, `enter` und `backtab`. Die Runtime ordnet ihnen die Clipper-Tastencodes zu und kodiert darstellbare Einzelzeichen in CP437. [Theia-Backend](../ide/extension/src/node/plypper-toolchain-server.ts) · [Protokoll der Runtime](../plypper/runner.py)

```mermaid
sequenceDiagram
    participant R as Python-Runtime
    participant B as Theia-Backend
    participant P as Textpanel
    R->>B: Bildschirmzustand als JSON-Zeile
    B->>P: onScreen
    P->>P: Canvas zeichnen
    P->>B: notifyKey
    B->>R: Taste als JSON-Zeile
```

| Feld im Bildschirmzustand | Inhalt |
| --- | --- |
| `columns` | Anzahl der Spalten |
| `lines` | Eine Unicode-Zeichenkette pro Bildschirmzeile |
| `attributes` | Ein Attributbyte pro Zelle, zeilenweise angeordnet und als Base64 kodiert |
| `palette` | 16 VGA-Farben als hexadezimale RGB-Werte |
| `cursor` | Nullbasierte Koordinaten und Cursorform oder `null` bei ausgeblendetem Cursor |

`TextPanelTerminal` begrenzt reguläre Bildschirmaktualisierungen auf höchstens 30 pro Sekunde. Vor dem Warten auf eine Taste und beim Programmende sendet es den aktuellen Zustand sofort. Beim Programmende bleibt der letzte Bildschirm ohne Cursor sichtbar. Im Debugger nutzt dasselbe Panel die Bildschirmdaten des DAP-Ereignisses `plypperScreen`. Tastendrücke gehen dort als `plypperKey` an den Debug-Adapter. [TextPanelTerminal](../plypper/text_panel.py) · [Debug-Adapter](../plypper/debug_adapter.py) · [Theia-Debug-Frontend](../ide/extension/src/browser/plypper-debug-frontend.ts)

Das Ausgabefenster zeichnet je Zelle Hintergrund und Zeichen und legt den Cursor darüber. Es verwendet die VGA-Palette und Monospace-Schriften wie Consolas oder DejaVu Sans Mono. Beim Vergrößern bleibt eine Zelle doppelt so hoch wie breit. Blinkende Zeichen werden im Fenster umgeschaltet. **Text resolution** ändert das Raster, wenn das Programm als Nächstes auf Tastatureingabe wartet. Dabei bleiben die Zellen erhalten, die in beide Raster passen. Der Debugger übermittelt den Moduswechsel mit `plypperTextMode`. Der Menüpunkt **Debug → Debug Project** öffnet dasselbe Ausgabefenster. [Canvas-Darstellung](../ide/extension/src/browser/clipper-text-panel.ts)

## Flipper-Grafik

`GRAPHMODE(4)` mit `FSCREEN()` öffnet im IDE-Ausgabefenster eine Grafikfläche
mit 640 × 480 Pixeln und 16 Palettenfarben. Vier weitere Modi bieten kleinere Farbflächen oder eine
Monochromfläche. `TEXTMODE()` kehrt zum Textraster zurück. [Flipper-Referenz](referenz/flipper.de.md)

Im Grafikmodus enthält der Bildschirmzustand zusätzlich `graphics` mit
`width`, `height`, `palette` und `pixels`. Pro Pixel enthält `pixels` einen
Palettenindex. Die Bytes stehen zeilenweise in Base64. Das IDE-Fenster sendet
Mausereignisse als `{"pointer":{"x":20,"y":24,"buttons":0}}` mit Koordinaten
auf der logischen Grafikfläche. Der Debugger verwendet dafür `plypperPointer`.
Der Grafikmodus ist über die IDE und über `--text-panel` verfügbar.

Ein Panel-Client kann mit `{"tablet":{"x":200,"y":100,"maxX":1000,"maxY":500,"buttons":1}}` eine Stiftprobe schicken. Der Ursprung der Tablettfläche liegt links unten. `TAB_MODE(1,1)` aktiviert die absolute Positionierung auf der gesamten Fläche.

## Ausgabe außerhalb der IDE

| Startweg | Darstellung und Eingabe |
| --- | --- |
| `plypper run main.ply` | Die Konsole gibt Farben und Cursorbewegungen mit ANSI-Sequenzen aus. Plypper liest die Eingabe über die native Windows-Konsole oder den Terminal-Eingabestrom. |
| `plypper run --window main.ply` | Das Tkinter-Fenster zeichnet die Zellen auf einem Tk-Canvas und verarbeitet Tastaturereignisse des Fensters. [`WindowTerminal`](../plypper/window.py) |

## Kompatibilitätsprüfung

DOSBox-X führt für die Referenzmessung das ursprüngliche CA-Clipper-Programm aus. `SAVESCREEN()` liefert den jeweiligen Ausschnitt als Folge aus Zeichen- und Attributbytes. Die Referenzläufe vergleichen diese Zellbytes und protokollieren zusätzlich die Cursorposition, Tastencodes und den Zustand des Programms. Die Pixelgestalt der Schrift ergibt sich aus der jeweiligen Darstellung.

```sh
python referenz/plattform.py
python referenz/programm.py --dos fall93
python referenz/fall93.py --dos
```

Der erste Befehl prüft gegen gespeicherte Referenzen. Der zweite baut und startet Fall 93 mit CA-Clipper neu und prüft den gepufferten LISTBOX-Ablauf. Der dritte prüft Einzeltasten im DOS-Original, in der Plypper-CLI und über das Textpanel-Protokoll. [Referenzfall 93](../referenz/dos/fall93/README.de.md) · [DOS-Referenzumgebung](../referenz/dos/README.de.md)
