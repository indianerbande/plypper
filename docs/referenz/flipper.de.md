# Flipper 5.0

[English](flipper.md)

Plypper setzt ein VGA-Profil der ProWorks Flipper Graphics Library um. Die Aufrufe verwenden eine logische Fläche von 640 × 480 Pixeln mit 16 Farben. Die IDE stellt sie dar. Für automatisierte Läufe gibt es `--text-panel`. Koordinaten beginnen links oben bei `(0, 0)`, `x` wächst nach rechts und `y` nach unten. [VGA-How-to](../howtos/flipper-vga.de.md) · [Textpanel-Protokoll](../textbildschirm.de.md#flipper-grafik)

## Initialisierung und Palette

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `FLIP_INIT([nZahlenpuffer [, nZeichenpuffer]])` | Initialisiert Flipper. Liefert beim ersten Aufruf `4`, bei wiederholtem Aufruf `-2`. Die optionalen Pufferargumente haben im Host keine Wirkung. |
| `GRAPHMODE(4)` | Liefert den VGA-Modus `18` für 640 × 480 und 16 Farben. Die Grafikfläche öffnet sich mit `FSCREEN()`. Andere Werte führen zu einem Laufzeitfehler. |
| `FSCREEN()` | Aktiviert nach `FLIP_INIT()` die Grafikfläche mit leerem Bild und Standardpalette. Bleibt die Fläche bereits aktiv, bleiben Bild und Palette erhalten. Liefert `NIL`. |
| `TEXTMODE()` | Kehrt zum Textraster zurück und liefert `NIL`. |
| `RET_BIOS()` | Gibt `18` in Grafik und `3` in Text zurück. |
| `SET_VGAPAL(nIndex, nRot, nGruen, nBlau)` | Setzt die Farbe eines Index von 0 bis 15. Die drei VGA-Komponenten liegen jeweils zwischen 0 und 63. Der Host skaliert auf RGB mit acht Bit je Kanal. Liefert `NIL`. |

`SET_VGAPAL()` ist ein zusätzlicher Aufruf aus dem Macapi-Kompatibilitätsprofil. `SET VIDEOMODE TO 18` aus Clipper bietet einen eigenen Weg zur Grafikausgabe mit Textdarstellung. Für das Flipper-Profil verwende `FSCREEN()`.

## Pixel, Rechtecke und Muster

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `FPSET(nX, nY, nFarbe)` | Schreibt den Farbindex eines Pixels. Vom Farbargument gehen die unteren vier Bits ein. Koordinaten außerhalb des Bildes ändern das Bild nicht. Liefert `NIL`. |
| `FPOINT(nX, nY)` | Liest den Farbindex als Zahl. Außerhalb der Fläche oder bei inaktivem Grafikmodus liefert der Aufruf `-1`. |
| `FBOX(nX1, nY1, nX2, nY2, nFarbe)` | Zeichnet einen einschließlich seiner Endpunkte sichtbaren Rechteckrahmen. Die Füllung verwendet das ausgewählte Muster. Bereiche außerhalb der Fläche werden abgeschnitten. Liefert `NIL`. |
| `PAT_EDFILL(nMuster, aZeilen [, nVordergrund [, nHintergrund]])` | Definiert Muster 2 bis 10 mit acht Zeilenbytes. Bit 7 steht jeweils ganz links. Ohne Vordergrundfarbe gilt die Zeichenfarbe des Rechtecks. Ohne Hintergrundfarbe bleiben die Null-Bits transparent. Liefert `NIL`. |
| `PAT_SETFIL(nMuster)` | Wählt `0` für einen ungefüllten Rahmen, `1` für eine Vollfläche oder eine zuvor definierte Musternummer. Liefert `NIL`. |

## Tastatur und Maus

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `KEY_PRESS()` | Wartet auf ein Ereignis. Gibt `2` für einen Tastendruck und `4` für ein Mausereignis zurück. In einem Protokolllauf ohne weitere Eingabe endet das Warten mit einem Fehler. |
| `KP_ASCII()` | Gibt den ASCII-Code des letzten dafür auswertbaren Tastendrucks zurück, etwa 27 für Esc. Bei Mausereignissen oder Tasten ohne diesen Code liefert der Aufruf `0`. |
| `MS_RESET()` | Aktiviert die Maus, setzt den internen Zeiger in die Mitte, blendet ihn aus und liefert `3`. |
| `MS_HALT()` | Deaktiviert Maus und Cursor. Liefert `NIL`. |
| `REGN_INIT(1)` | Akzeptiert die Initialisierung mit einer Region und liefert `NIL`. Eigene Regionsgrenzen und Regionsereignisse sind offen. |
| `CUR_DEFINE(nHotX, nHotY, aBildmaske, aCursormaske)` | Definiert einen Cursor mit einem Hotspot und zwei Arrays zu je 16 Zeilenmasken. Bit 15 steht links. Die Bildmaske erhält gesetzte Bildbits. Die Cursormaske invertiert danach die entsprechenden Farbindizes mit XOR 15. Liefert `NIL`. |
| `MS_CURSOR(9)` | Akzeptiert den benutzerdefinierten Cursor. Weitere Cursorformen sind offen. Liefert `NIL`. |
| `MS_CURON()` | Macht den definierten Cursor bei aktiver Maus sichtbar. Liefert `NIL`. |

Weitere Grafikmodi, grafische Texttreiber, Linien und Kreise, Diagramme, PCX, CAD, Menüs und Drucker- bzw. Plotterfunktionen gehören noch zu den offenen Bereichen. [Sämtliche registrierten Flipper-Aufrufe](../../plypper/flipper.py)
