# Flipper 5.0

[English](flipper.md)

Plypper stellt Flipper-Grafik im IDE-Ausgabefenster dar. Für automatisierte Läufe gibt es `--text-panel`. Koordinaten beginnen links oben bei `(0, 0)`. X wächst nach rechts, Y nach unten. [VGA-How-to](../howtos/flipper-vga.de.md) · [Textpanel-Protokoll](../textbildschirm.de.md#flipper-grafik)

## Initialisierung und Grafikmodi

`FLIP_INIT([nZahlenpuffer [, nZeichenpuffer]])` liefert beim ersten Aufruf `4` und bei erneuter Initialisierung `-2`. Die Vorgaben für die Diagrammpuffer sind 6000 und 1000 Byte. `FREE_BUF()` gibt die Puffer frei. `GRAPHMODE(nModus)` wählt den nächsten Grafikmodus und gibt dessen BIOS-Wert zurück. Ein unbekannter Modus liefert `-1`.

| Modus | BIOS-Wert | Fläche | Farben |
| --- | ---: | --- | ---: |
| 1 | 13 | 320 × 200 | 16 |
| 2 | 14 | 640 × 200 | 16 |
| 3 | 16 | 640 × 350 | 16 |
| 4 | 18 | 640 × 480 | 16 |
| 9 | 15 | 640 × 350 | 2 |

`FSCREEN()` aktiviert den vorgewählten Modus mit leerer Fläche und Standardpalette. Auf einer bereits aktiven Grafikfläche bleibt das Bild erhalten. `TEXTMODE()` kehrt zum Textraster zurück. `RET_BIOS()` liefert den aktiven Grafikwert oder `3` im Textmodus. `GRMAX_X()` und `GRMAX_Y()` liefern die höchsten Koordinaten der zuletzt geöffneten Fläche.

`SET_PAL(nIndex [, nFarbe])` verwaltet die Zuordnung für Diagrammfarben. `SET_VGAPAL(nIndex, nRot, nGruen, nBlau)` setzt die sichtbare RGB-Farbe eines Palettenindex. Die VGA-Komponenten liegen jeweils zwischen 0 und 63. `SET_VGAPAL()` stammt aus dem Macapi-Kompatibilitätsprofil.

## Zeichnen und Ansichten

| Aufrufe | Wirkung |
| --- | --- |
| `FPSET()`, `FPOINT()`, `CLS_SCREEN([nFarbe])` | Schreiben oder lesen einen Pixel und löschen die aktive Fläche. Außerhalb des sichtbaren Ausschnitts liefert `FPOINT()` den Wert `-1`. |
| `FLINE(x1,y1,x2,y2,nFarbe)`, `PLINE(x,y,nLaenge,nWinkel,nFarbe)` | Zeichnen eine Linie zwischen Endpunkten oder in eine Richtung. Winkel bei `PLINE()` sind Zehntelgrad, 900 zeigt nach oben. |
| `FBOX()`, `FCIRCLE()`, `FOVAL()`, `FPOLY_LINE()` | Zeichnen Rechtecke, Kreise, Ellipsen und Linienzüge. `FPOLY_LINE(x,y,aPunkte,nFarbe)` erwartet ein flaches Array mit abwechselnden relativen X- und Y-Werten. Ein Füllmuster schließt die Figur. |
| `FILLAREA(x,y,nFarbe,nGrenze [, nMuster])`, `PAINTAREA(x,y,nFarbe,nGrenze)` | Füllen die ab dem Startpixel zusammenhängende Fläche bis zur Grenzfarbe. |
| `PAT_SETLIN(nMuster)`, `PAT_SETFIL(nMuster)`, `PAT_EDFILL()` | Wählen Standardmuster 0–10 für Linien oder Flächen. Flächenmuster 0 zeichnet nur den Rand, Muster 1 füllt vollflächig. Muster 2–10 sind mit acht Zeilenbytes und optionalen Vorder- und Hintergrundfarben änderbar. |
| `SET_XOR([nModus])`, `PIE_ASPECT([nVerhaeltnis])` | Lesen oder setzen den XOR-Zeichenmodus und das Seitenverhältnis für `PLINE()`. |
| `VIEW_OPEN()`, `VIEW_SWAP()`, `VIEW_CLOSE()` | Öffnen, wechseln und schließen pixelbasierte Ausschnitte. Der Ausschnitt 0 bezeichnet die gesamte Grafikfläche. `VIEW_OPEN(x1,y1,x2,y2,nHintergrund,nSichern)` richtet die horizontalen Grenzen auf Byte-Grenzen aus. |
| `VIEW_CURR()`, `VIEW_WIDE()`, `VIEW_HIGH()`, `VIEW_XMIN()`, `VIEW_YMIN()`, `IN_VIEW()` | Lesen den aktiven Ausschnitt, seine Größe und Position oder prüfen eine absolute Position. |
| `SET_WORLD()`, `WLD_*()`, `ATX()`, `ATY()` | Verwalten Weltkoordinaten pro Ausschnitt. Die Koordinatenumrechnung verwendet Typ 0 für Weltkoordinaten, 1 für Diagrammachsen und 2 für relative Bildschirmkoordinaten von 0 bis 100. |

## Bilder und Diagramme

`PIC_GET()` kopiert einen rechteckigen Ausschnitt in den Speicher. `PIC_PUT(x,y,nAktion)` setzt ihn ein. Aktion 1 ersetzt die Pixel, 2 invertiert das Quellbild, 3–5 verknüpfen es per AND, OR oder XOR mit dem Ziel. `PIC_FREE()` gibt das Bild frei. `PCX_HEADER(cDatei,aHeader)` füllt zwölf Headerfelder. `FPCX_PUT(x,y,cAktion,cDatei)` verarbeitet indizierte PCX-Bilder mit bis zu 16 Farben. Die Aktionen sind P, R, A, O und X in der Reihenfolge von `PIC_PUT()`.

`INITDATA(nSpalten)` richtet den Puffer einschließlich der X-Spalte ein und liefert wie im DOS-Referenzlauf `NIL`. `STORE_DATA()` schreibt eine Zeile und liefert deren Nummer ab 1. `STORE_VAL(nZeile,nSpalte [, nWert])` liest oder ändert einen Wert. Spalte 0 ist die X-Spalte. `RET_COUNT()`, `RET_MIN()`, `RET_MAX()` und `RET_TOTAL()` liefern Pufferstatistiken. `AUTO_SCALE()` ermittelt die von `RET_XLOW()`, `RET_XUP()`, `RET_YLOW()` und `RET_YUP()` gelieferten Grenzen. Im geprüften DOS-Build lieferten `RET_MIN()` und `RET_MAX()` die Spaltensumme. Plypper liefert dafür den kleinsten und größten Wert gemäß Referenzhandbuch.

`SET_TYPE()`, `SET_COLOR()` und `PLOT()` unterstützen Linien- und Punktdiagramme mit automatischer Skalierung. Die Achsen und Kurven werden im Host gerastert. Achsbeschriftungen, Balken- und Kreisdiagramme sind offen.

## Eingabe und Druckausgabe

`KEY_PRESS()` liefert 2 bei einem Tastendruck und 4 bei einem Mausereignis. `KP_ASCII()`, `KP_SCAN()`, `KP_ABS_X()`, `KP_ABS_Y()` und `KP_BUTTON()` lesen Daten des letzten Ereignisses. `MS_RESET()` aktiviert die Maus, zentriert den Zeiger und liefert 3. `MS_SETXY()`, `MS_WINDOW()`, `MS_CURR_X()`, `MS_CURR_Y()` und `MS_BUTTON()` steuern oder lesen die Zeigerposition und Tasten. `CUR_DEFINE()` erwartet zwei Arrays mit je 16 Maskenzeilen. `MS_CURSOR(9)`, `MS_CURON()`, `MS_CUROFF()` und `MS_HALT()` steuern den benutzerdefinierten Cursor. `REGN_INIT(1)` akzeptiert die Initialisierung für Macapi.

`PRT_AREA()` und `PRT_SCREEN()` schreiben Farbraster als Seiten in eine PostScript-Datei für den Host-Druckworkflow. Standardziel ist eine Datei mit dem Programmnamen und der Endung `.ps`. Mit `SET PRINTER TO "grafik.ps"` lässt sich ein Ziel wählen. `PRT_SCALE()` wählt Zentimeter, Zoll oder absolute Skalierung. Größen und Ränder werden in Hundertsteln angegeben. `PRT_STAT()` und `RET_PRTDN()` geben Status und Fortschritt der Dateiausgabe zurück. Das PostScript-Dokument lässt sich anschließend über das Drucksystem des Hosts ausgeben.

## Kompatibilitätsstand

Fall 125 vergleicht Modi, ausgewählte Pixelwerte, alle Standardmuster, Ausschnitte, Bildoperationen und Diagrammdaten mit DOS. PCX-Anzeige, Diagrammraster, Mausereignisse und PostScript-Dateien haben zusätzliche Host-Tests. Kreis- und Ellipsenkonturen können pixelweise abweichen. Flipper-Schriften, grafische Eingabemasken, Menü- und CAD-Funktionen, PIC-Dateien sowie die spezialisierten Drucker-, PostScript- und Plottertreiber bleiben offen. [DOS-Fall 125](../../referenz/dos/fall125/README.de.md) · [Host-Tests](../../tests/test_flipper.py) · [Registrierte Aufrufe](../../plypper/flipper.py)
