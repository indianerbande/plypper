# Flipper-Diagramme und Polynomanpassung

[English](flipper-charts.md) · [Flipper-Referenz](flipper.de.md)

## Datenauswertung

`POLY_FIT(Spalte, Grad, Linie)` passt ein Polynom vom Grad 1 bis 8 an bis zu 50 Punkte des aktiven Datenbereichs an. Mit 0 für `Linie` erfolgt die Rechnung ohne Grafikbildschirm. `RET_BCOEF(0)` liefert den konstanten Term und `RET_BCOEF(i)` den Koeffizienten von x hoch i. `RET_DF()` liefert den gewählten Grad, `RET_R2()` das Bestimmtheitsmaß. Bei singulären Daten oder höherem Grad, als die Daten tragen, liefern die Abfragen null.

```clipper
Flip_Init(6000)
InitData(2)
FOR n := 0 TO 6
   Store_Data(n, 2 + 3*n + 4*n*n)
NEXT
Poly_Fit(1, 2, 0)
? Ret_BCoef(0), Ret_BCoef(1), Ret_BCoef(2)   // 2, 3, 4
```

`POLY_PLOT(Farbe, xMin, xMax, Grad, b0, ..., bn)` zeichnet ein Polynom mit vorgegebenen Koeffizienten auf die letzten Achsen. `SPLINE(Spalte)` verbindet die Punkte einer Reihe mit einer interpolierten Kurve. `POLY_SEG(Pixel)` und `SPLINE_SEG(Pixel)` steuern die Abtastweite. Der Host verwendet für Splines vier benachbarte Kontrollpunkte. Das Raster und die letzten Stellen einer Polynomanpassung können vom DOS-Ergebnis abweichen.

`SET_MVALUE(Wert)` bestimmt den Vergleichswert für `SET_MISS(Modus)`. Die Modi 1, 2 und 3 übergehen Y-Werte, die dem Vergleichswert entsprechen, darunter oder darüber liegen. Modus 4 prüft beide Koordinaten auf Gleichheit. Modus 0 berücksichtigt alle Punkte. `SET_MSTYLE(1)` unterbricht Linien an Fehlwerten, 0 verbindet die übrigen Punkte. Bei der linearen Regression durchläuft die Originalbibliothek zur Fehlwerterkennung die Pufferplätze in einer eigenen Reihenfolge. Dadurch kann derselbe Fehlwert bei der Regression eine andere Zeile ausschließen als beim Zeichnen einer Linie. [DOS-Fall 132](../../referenz/dos/fall132/README.de.md)

Ein Datum auf der X-Achse zählt die Tage seit dem 1. Januar 1900. Bei Texten verwendet die X-Achse die Zeilennummer ab null. Wiederholte Beschriftungen erhalten jeweils eine eigene Position. `STORE_VAL(Zeile,0)` liefert diese numerische Koordinate. Bei einer logarithmischen numerischen Achse verwendet die lineare Regression den Zehnerlogarithmus der Koordinate.

## Achsen, Symbole und Legenden

| Aufrufe | Wirkung |
| --- | --- |
| `SET_XLOG()`, `SET_YLOG()` | Aktivieren logarithmische Achsen zur Basis 10 für positive numerische Koordinaten. Das zweite Argument von `SET_YLOG` wählt die linke (1) oder die rechte (2) Achse. |
| `SET_XSPACE()`, `SET_YSPACE()` | Halten an beiden Enden einer linearen Skala einen halben Teilstrichabstand frei. |
| `SET_XSKIP()`, `SET_YSKIP()`, `SET_OLAP()` | Bestimmen den Abstand der Beschriftungen. Überlappende X-Beschriftungen erscheinen versetzt oder werden ausgelassen. |
| `X_SCALE(Text, x)`, `Y_SCALE(Text, y)` | Zeichnen eine eigene Skalenbeschriftung an einer Datenkoordinate. |
| `ADD_YSCALE(x, Seite, Untergrenze, Obergrenze, Schritt, Farbe [,alt,neu])` | Zeichnet eine weitere Y-Achse an einer Pixelposition und ersetzt die Skalierung dieser Seite. Das optionale Wertepaar richtet die beiden Skalen aneinander aus. |
| `SET_ZLINE()`, `HORZ_BAR()`, `VERT_BAR()` | Setzen den Ausgangswert einer Balkenreihe oder zeichnen einzelne gemusterte Balken in Pixelkoordinaten. Die Breite 0,25 ergibt ein Viertel des Teilstrichabstands. |
| `SET_STYLE(Spalte, Stil)`, `SAY_MARK(x,y,Stil,Farbe)` | Wählen den Stil einer Reihe oder zeichnen ein Punktsymbol in Pixelkoordinaten. Die Stile 1–6 umfassen Plus, Dreiecke, Raute, Quadrat und Kreuz. Bei 7–10 sind die Vielecke gefüllt. |
| `MARK_SIZE(horizontal, vertikal)` | Legt die Teiler für die Symbolgröße relativ zum Ausschnitt fest. Referenzargumente liefern die aktuellen Teiler. |
| `SET_G_FONT()`, `SET_L_FONT()`, `SET_S_FONT()` | Wählen Schrifthandles für Titel, Achsen- und Segmentbeschriftung sowie Skala und Legende. |
| `GRF_COLORS()` | Setzt die Farben für Rahmen, Gitter, Skala, Achsentitel, Haupttitel, Legendenhintergrund und Rahmenhintergrund in dieser Reihenfolge. Numerisch initialisierte Referenzargumente lesen die Farben aus. |
| `LEGEND_SET(Spalte,Text)`, `LEGEND_SAY(x,y,Richtung [,Ausrichtung,Lage,Rahmen,Abstand])` | Speichert Texte bis 20 Zeichen und zeichnet sie horizontal (0) oder vertikal (1) an einer Bildschirmposition. Bei einem zu langen Ersatztext bleibt die bisherige Beschriftung erhalten. |
| `FLP_RESET()` | Setzt die Diagrammeinstellungen zurück und behält Daten sowie Ergebnisse der Polynomanpassung. Achsenabstände, Beschriftungsintervalle, Symbolgröße und Linienstil bei Fehlwerten bleiben wie im DOS-Profil erhalten. |

[Rastertests auf dem Host](../../tests/test_flipper_charts.py) · [DOS-Referenzfall](../../referenz/dos/fall132/README.de.md)
