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
| 9 | 15 oder 17 | 640 × 350 oder 640 × 480 | 2 |

`RET_CARD()` und `RET_DISPLY()` melden den logischen Adapter und Bildschirm. Nach `SET_DISPLY(1)` schaltet `GRAPHMODE(1)` auf CGA mit 320 × 200 Pixeln und vier Farben. `FCOLOR(nHintergrund,nPalette)` wählt dort die sichtbaren Farben. Der VGA-Adapter meldet für Modus 9 zunächst BIOS-Modus 17, nach Wahl eines EGA-Modus den Wert 15.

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

`CAP_MOVE()` liest oder setzt den aktuellen Zeichenpunkt. `FLINE()` und `FBOX()` akzeptieren `-1347` für den aktuellen Punkt und `-2415` für relative Endkoordinaten. `FDRAW()` verarbeitet Bewegungsfolgen wie `BM60,50C7R10D5NL3`. `FCIRCL_ARC()` und `FOVAL_ARC()` zeichnen offene Bögen. `FCIRC_CLOS()` und `FOVAL_CLOS()` schließen den Bogen mit einer Sehne. `FPIE()` verbindet die Bogenenden mit dem Mittelpunkt. Winkel verwenden Zehntelgrad. `ABS_TO_X()` und `ABS_TO_Y()` rechnen Pixel in Welt-, Achsen- oder relative Koordinaten zurück.

## Bilder und Diagramme

`PIC_GET()` kopiert einen rechteckigen Ausschnitt in den Speicher. `PIC_PUT(x,y,nAktion)` setzt ihn ein. Aktion 1 ersetzt die Pixel, 2 invertiert das Quellbild, 3–5 verknüpfen es per AND, OR oder XOR mit dem Ziel. `PIC_FREE()` gibt das Bild frei. `PCX_HEADER(cDatei,aHeader)` füllt zwölf Headerfelder. `FPCX_PUT(x,y,cAktion,cDatei)` verarbeitet indizierte PCX-Bilder mit bis zu 16 Farben. Die Aktionen sind P, R, A, O und X in der Reihenfolge von `PIC_PUT()`.

`FPIC_CREAT()` und `FPIC_OPEN()` öffnen indizierte PIC-Dateien der Typen 1 (CGA, zwei Bit je Pixel), 3 (EGA/VGA, vier Bit-Ebenen) und 9 (monochrom, eine Bit-Ebene). `FPIC_GET()` und `FPIC_PUT()` schreiben und lesen einzelne Bilder. Index 0 beim Speichern wählt den nächsten freien Platz. `FPIC_DEL()` entfernt den Index. `FPIC_PACK()` kompaktiert die geschlossene Datei. `RET_FSIZE()`, `RET_PICTYP()` und `IS_FINDEX()` lesen Kapazität, Typ und Belegung. `PCX_TO_PIC()` und `PIC_TO_PCX()` übertragen indizierte Bilder zwischen beiden Formaten.

`VIDEO_PAGE(nSichtbar,nSchreibseite)` wählt zwei logische Seiten mit Nummern von 0 bis 7. `COPY_VPAGE()` kopiert eine Seite. `INIT_VIDEO()` setzt den Bildstapel zurück. `PUSH_PIC()` und `POP_PIC()` sichern und restaurieren bis zu zehn Ausschnitte in umgekehrter Reihenfolge.

`INITDATA(nSpalten)` richtet den Puffer einschließlich der X-Spalte ein und liefert wie im DOS-Referenzlauf `NIL`. `STORE_DATA()` schreibt eine Zeile und liefert deren Nummer ab 1. `STORE_VAL(nZeile,nSpalte [, nWert])` liest oder ändert einen Wert. Spalte 0 ist die X-Spalte. `RET_COUNT()`, `RET_MIN()`, `RET_MAX()` und `RET_TOTAL()` liefern Pufferstatistiken. `AUTO_SCALE()` ermittelt die von `RET_XLOW()`, `RET_XUP()`, `RET_YLOW()` und `RET_YUP()` gelieferten Grenzen. Im geprüften DOS-Build lieferten `RET_MIN()` und `RET_MAX()` die Spaltensumme. Plypper liefert dafür den kleinsten und größten Wert gemäß Referenzhandbuch.

`PLOT()` unterstützt Linien-, Flächen-, Balken-, Stapelbalken- und Punktreihen. `SET_AREA()` legt den Diagrammrahmen in Prozent des Ausschnitts fest. `BUFF_LIMIT()` beschränkt die Auswertung auf einen Zeilenbereich. `SET_GRID()`, `SET_LN_PAT()`, `SET_BARPER()` und `HISTOGRAM()` steuern Gitter, Linien und Balkenbreite. `SET_YSIDE()` ordnet eine Reihe der linken oder rechten Y-Achse zu. `SET_XMAN()` und `SET_YMAN()` aktivieren manuelle Skalen. Die Aufrufe mit `MIN`, `MAX` und `INC` setzen Grenzen und Schrittweite. `G_LABEL()`, `X_LABEL()` und `Y_LABEL()` setzen Titel und Achsentexte.

`PIE()` zeichnet ein Kreisdiagramm aus den positiven Werten einer Spalte. Die parallelen Spalten für Farbe, Füllmuster und Versatz wählen `PIE_COLORS()`, `PIE_STYLE()` und `PIE_EXPLOD()`. `PIE_ROTATE()` und `PIE_LABEL()` steuern Drehung und Beschriftungsabstand.

`REGRESS()` berechnet lineare Regression. `RET_SLOPE()`, `RET_YINTER()`, `RET_R()` und `RET_COEF()` liefern Steigung, Achsenabschnitt, r und r². `SCI_NOT()` liefert die Mantisse, `RET_EXPON()` den Zehnerexponenten.

## Grafische Schriften

`FONT_OPEN()` lädt Bitmap- (`.@`) und Strichschriften (`.#`). Geladene Schriften erhalten Handles ab 4. Die Handles 1 bis 3 stellen CP437-Zellen mit 8×8, 8×14 und 8×16 Pixeln bereit. `FONT_NEW()` wählt eine Schrift, `FONT_CURR()` liest das aktive Handle und `FONT_CLOSE()` entfernt eine geladene Schrift. `FONT_COLOR()`, `FONT_MAGNI()`, `FONT_SPACE()`, `FONT_ROTAT()`, `FONT_ALIGN()` und `FONT_UNDER()` steuern Farbe, Größe, Abstand, Drehung, Ausrichtung und Unterstreichung.

`SAY_TEXT()` schreibt in Pixelkoordinaten, `SAY_FIXED()` auf einem Zeichenraster und `SAY_FMT()` mit Formatwechseln innerhalb einer Zeichenkette. `LINE_LEN()` misst den Text. Die mitgelieferten Schriften verwenden freie CP437-Bitmaps. [Modern DOS über PC Face](https://github.com/susam/pcface#license) · [font8x8](https://github.com/dhepper/font8x8)

`GET_SAY()` nutzt dieselben Pixelkoordinaten. `GET_GET()` bearbeitet ein grafisches Textfeld und unterstützt die PICTURE-Zeichen `A`, `!`, `X` und `9`. `GET_COLOR()` und `GET_CURSOR()` legen Farben und Cursor fest. `GET_COL()` und `GET_ROW()` liefern die aktuelle Pixelposition.

## Eingabe und grafische Menüs

`KEY_PRESS()` liefert 2 bei einem Tastendruck, 4 bei einer Mausaktion, 8 beim Wechsel der Mausregion, 16 beim Timer und 32 bei einer Menüauswahl. `KP_ASCII()`, `KP_SCAN()`, `KP_TIME()`, `KP_MSTATE()` und die Koordinatenabfragen lesen Daten des letzten Ereignisses. `REGN_INIT()` und `REGN_SET()` definieren rechteckige Mausregionen. `REGN_ON()` und `REGN_OFF()` schalten Regionen um, `MS_REGION()` liefert die aktuelle Region. `MS_CURSOR()` wählt eine der neun Formen. Mit `CUR_DEFINE()` lässt sich Form 9 ändern. `TIME_SET()` plant einen Timer in BIOS-Takten. `TIME_STOP()` und `TIME_START()` unterbrechen und starten den Timer.

`MENU_OPEN()` erzeugt einen Menüstapel. `MENU_ITEM()` und `BUTTON_ADD()` registrieren Textschaltflächen oder rechteckige Trefferflächen. `MENU_WAKE()` aktiviert die Auswahl über `KEY_PRESS()`. `MENU_ONLY()` wartet auf eine Auswahl dieses Menüs und gibt die Schaltflächennummer zurück. `MENU_SLEEP()` restauriert einen gesicherten Hintergrund. `KP_MENU()` und `KP_ITEM_NO()` lesen die letzte Auswahl. `SCROLL_BAR()` und `SCROLL_HOT()` zeichnen Bildlaufleisten und werten die Zeigerposition aus.

## Druckausgabe

`PRT_AREA()` und `PRT_SCREEN()` schreiben Farbraster als Seiten in eine PostScript-Datei für den Host-Druckworkflow. Standardziel ist eine Datei mit dem Programmnamen und der Endung `.ps`. Mit `SET PRINTER TO "grafik.ps"` lässt sich ein Ziel wählen. `PRT_SCALE()` wählt Zentimeter, Zoll oder absolute Skalierung. Größen und Ränder werden in Hundertsteln angegeben. `PRT_STAT()` und `RET_PRTDN()` geben Status und Fortschritt der Dateiausgabe zurück. Das PostScript-Dokument lässt sich anschließend über das Drucksystem des Hosts ausgeben.

## Mauskoordinaten, Makros und Fehler

`POS_SIZE()` ermittelt Feldbreite und Nachkommastellen aus dem Weltmaßstab. `POS_SIZE(8,2)` setzt die Werte, `POS_SIZE(@breite,@dezimal)` liest sie. `POS_ATTR()`, `POS_COLOR()` und `POS_ONOFF()` konfigurieren die Positionsanzeige für eine Mausregion. `POS_REFER(x,y)` setzt den Bezugspunkt, `POS_ABS(1)` zeigt Beträge an. `POS_HORZ()` und `POS_VERT()` liefern die berechneten Koordinaten. Im mit `REGN_SNAP()` gewählten Ausschnitt kann die rechte Maustaste mit `POS_SNAP()` Objektpunkte oder das CAD-Raster ansteuern.

`KEY_MACRO("Az")` ersetzt das ausstehende Makro. Die nächsten beiden Aufrufe von `KEY_PRESS()` liefern wie unter DOS jeweils 514 (Makro und Tastatur zusammen). `KP_ASCII()` liefert 65 und 122. Das Textpanel akzeptiert auch Tablettereignisse. `TAB_MODE()` schaltet zwischen absoluten und relativen Koordinaten um, `TAB_RESIZE()` setzt den aktiven Bereich. [Textpanel-Protokoll](../textbildschirm.de.md#flipper-grafik)

`RET_ERRFUN()` liefert die Funktionsnummer des zuletzt erfassten Fehlers, `RET_ERROR()` seinen Code. Im geprüften DOS-Build löscht jede der beiden Abfragen die Funktionsnummer. Der Fehlercode bleibt lesbar. Wer beide Angaben braucht, ruft zuerst `RET_ERRFUN()` auf. `VW_FLOPEN("TEMP.VW")` legt eine neue Arbeitsdatei für gesicherte Ansichten an. `VW_FLCLOSE()` übernimmt noch benötigte Bilddaten in den Speicher und entfernt die Datei.

## Clipper-Text im Grafikmodus

`DRV_SETUP(25,80)` aktiviert das Zeichenraster für normale `@ … SAY`-, `GET`- und `READ`-Operationen. `DRV_FONT()` wählt eine Flipper-Schrift, `DRV_SIZE()` ändert die Rastergrenzen. `DRV_CURSOR()` setzt Farbe und Höhe des Cursors. `DRV_SCROLL()` liefert die Zahl der Scrollvorgänge seit der letzten Abfrage. Für das Scrollen benötigt `DRV_SETUP()` beide Abmessungen. `DRV_WRITE(cBild)` zeichnet ein im Textmodus mit `SAVESCREEN()` gesichertes Bild einschließlich Farbattributen. `TEXTMODE()` stellt die ursprünglichen Rastermaße wieder her. Dieses Summer-’87-Profil ist auf dem Host mit einem bearbeiteten GET-Feld, Bildschirmsicherung, Cursor und Scrollen geprüft.

## CAD, Diagramme und Druckertreiber

Die CAD-Referenz beschreibt Objektgruppen, Mausbearbeitung und den Dateiaustausch mit DOS. Die Diagrammreferenz behandelt logarithmische Achsen, Polynomanpassung und Splines. Die Druckerreferenz beschreibt Rasterseiten, PostScript, HP-GL und Druckertabellen. [CAD](flipper-cad.de.md) · [Diagramme und Auswertung](flipper-charts.de.md) · [Druck und Plotter](flipper-output.de.md)

## Kompatibilitätsstand

Plypper registriert 367 der 375 Aufrufe aus dem Norton Guide. Ein weiterer Eintrag, `ENTER_PNT()`, ist ein Rückruf in das Clipper-Programm. Die sieben verbleibenden Aufrufe sind `BIOS_MODE()`, `COM_SETUP()` und die fünf `ICOM_*`-Funktionen.

Die DOS-Fälle 125 bis 135 prüfen unter anderem CGA- und VGA-Bilder, CAD-Dateien in beiden Richtungen, Eingabe, Diagrammwerte und Druckereinstellungen. Mit den Originaldateien lässt sich außerdem das Zeichnen und Speichern eines Rechtecks im unveränderten `C_DEMO.PRG` nachspielen. Der Aufruf lautet `python3 referenz/flipper_demo.py /pfad/zur/ausgepackten/Flipper-Distribution`. Derselbe Lauf prüft in `G_EXAM28.PRG` ein reguläres Clipper-GET im Grafikmodus. Die Rasterung von Schriften, Konturen und Diagrammen kann vom DOS-Original abweichen. Direkte serielle Hardware und herstellerspezifische BIOS-Modi liegen außerhalb des Hostprofils. [DOS-Referenzfälle](../../referenz/dos/README.de.md) · [Demo-Prüfung](../../referenz/flipper_demo.py) · [Host-Tests](../../tests/test_flipper.py)
