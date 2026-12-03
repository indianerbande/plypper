# Flipper 5.0 CAD

[English](flipper-cad.md) · [Flipper-Referenz](flipper.de.md)

Flipper verwaltet Zeichnungen in nummerierten Ebenen. Ein Objekt umfasst Typ, Farbe, Füllung, Muster oder Schriftkennung, Beschreibung und Koordinatenarray. Koordinaten beziehen sich auf das Weltkoordinatensystem des aktuellen Ausschnitts. Ebene 0 dient als Zwischenablage. Eine neu geöffnete Ebene wird aktiv. Die Vordergrundfarbe `-1` übernimmt die Ebenenfarbe.

```clipper
Flip_Init(6000)
FScreen()
Layer_Open(11)
Cad_Setup(17,0)
Obj_Add(3,-1,0,0,{10,9,2,20,19,1},"Diagonale",0)
Objs_Map()
Objs_Save("ZEICHNUNG.CAD")
TextMode()
```

Das Beispiel erzeugt eine Linie zwischen zwei Punkten. Die erste Dreiergruppe enthält Startkoordinaten und Punktanzahl. Jede weitere enthält Koordinaten und Zeichenanweisung. Rechtecke, Polygonzüge, Linien, Kreise, Ellipsen, Bögen, Sektoren und Texte verwenden die Typnummern der Originalbibliothek. `OBJ_ARRSIZ()` liefert die benötigte Arraygröße für die Eigenschaften und Koordinaten des gewählten Objekts. `OBJ_ARRPNT(a)` füllt das bereitgestellte Array. Bei Gruppen wiederholt sich die Feldfolge für jedes Einzelobjekt.

| Aufgabe | Aufrufe |
| --- | --- |
| Ebenen öffnen, wählen, einblenden, abfragen und schließen | `LAYER_OPEN`, `LAYER_CURR`, `LAYER_ON`, `LAYER_NUM`, `LAYER_CNT`, `LAYER_INFO`, `LAYER_CLOS` |
| Objekte anlegen, wählen, bearbeiten, kopieren und löschen | `OBJ_ADD`, `OBJ_FIND`, `OBJ_EDIT`, `OBJ_COPY`, `OBJ_DELETE`, `OBJ_TO_BUF`, `OBJ_FR_BUF` |
| Objekt am Mauszeiger ermitteln | `HOT_VIEW`, `OBJ_HOT`, `OBJ_HOTPNT`, `HOT_LAYER`, `HOT_NUMBER`, `HOT_SEQ`, `HOT_X`, `HOT_Y`, `HOT_MARKED`, `HOT_COLOR` |
| Mit der Maus zeichnen und bearbeiten | `CAD_SETUP`, `MS_OBJECT`, `OBJ_MOVE`, `OBJ_MOVPNT`, `MOV_TO_PNT`, `ENTER_FLAG`, `GRID_SET`, `GRID_PNT` |
| Letzten Zeichenvorgang abfragen | `RET_STR_X`, `RET_STR_Y`, `RET_END_X`, `RET_END_Y`, `RET_RADIUS` |
| Gruppen wählen und verändern | `MARK_WIND`, `MARK_SNAP`, `MARK_COMB`, `MARK_BREAK` |
| Ansicht neu zeichnen, Zeichnung dazuladen und speichern | `OBJS_MAP`, `OBJS_READ`, `OBJS_SAVE` |

`HOT_VIEW(n)` aktiviert Objekttreffer im Ausschnitt `n`. Die Auswahl liefert Weltkoordinaten. CAD verwendet die Maus- und Tastaturereignisse des Grafikpanels. Ein Clipper-Programm kann in seiner Routine `ENTER_PNT()` genaue Koordinaten erfassen und mit `MOV_TO_PNT(x,y)` und `ENTER_FLAG(n)` übergeben. Bei einem Textobjekt übernimmt die Eingabetaste die Beschriftung, Escape bricht die Eingabe ab.

**Besonderheiten der DOS-Version.** Die ausgelieferte Clipper-5-Bibliothek durchsucht mit `OBJ_FIND(n)` Ebene 1, auch bei Angabe des optionalen Ebenenarguments. Maustreffer werden über die durchsuchbaren Ebenen hinweg gezählt. Ein markiertes Objekt meldet die Markierungsfarbe. Bei `OBJ_EDIT` verwendet die Clipper-5-Anbindung für Farbe, Füllung und Muster jeweils den vorangehenden numerischen Parameter. Ein logisches Falsch erhält die bisherige Eigenschaft.

**Zeichnungsdateien.** `OBJS_READ()` fügt die gespeicherten Gruppen ihren Ebenen hinzu und hebt die Markierung jeder importierten Gruppe auf. Bestehende Objekte bleiben bei einem Lesefehler erhalten. Lesen und Speichern verwenden den angegebenen Dateinamen. Erfolg liefert 1, ein Fehler 0. DOS speichert Real-Mode-Zeiger in den Datensätzen. Plypper rekonstruiert die Verknüpfungen beim Lesen und speichert beim Schreiben, welche Verknüpfungen vorhanden sind.

Referenzfall 131 liest dieselbe synthetische Objektgruppe aus zwei Dateien, jeweils einmal unter DOS und in Plypper gespeichert. Beide Implementierungen liefern Kurve, Text, Polygonzug, Beschreibungen und Koordinaten. Die Hosttests prüfen auch das Verschieben eines Punkts, das Einrasten am Raster und am Objekt, Abbruch und unvollständige Dateien. Kurven, Textbegrenzungen und interaktives Zeichnen verwenden den Rasterzeichner von Plypper. [Referenzfall 131](../../referenz/dos/fall131/README.de.md)
