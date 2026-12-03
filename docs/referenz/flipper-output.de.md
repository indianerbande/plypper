# Flipper 5.0 am Drucker und Plotter

[English](flipper-output.md) · [Flipper-Referenz](flipper.de.md)

## Vektordateien

`PS_OPEN("FILE")` öffnet eine PostScript-Datei, `HP_OPEN("FILE")` eine HP-GL-Datei. Danach wählt `FSCREEN()` die Zeichenfläche für die Ausgabe. Die normalen Grafikfunktionen zeichnen auf diese Fläche. `PS_EJECT()` schließt eine Seite ab. Weitere Zeichnungen beginnen eine neue Seite. `PS_CLOSE()` schreibt auch eine noch offene letzte Seite. `RET_HP()` liefert 2 für eine Datei, 1 für ein umgeleitetes Gerät und 0 für den Bildschirm.

```clipper
FLIP_INIT(6000)
SET PRINTER TO "diagramm.ps"
PS_OPEN("FILE")
FSCREEN()
PS_LNWIDTH(15, 15)
FLINE(10, 20, 30, 40, 15)
PS_EJECT()
PS_CLOSE()
SET PRINTER TO
```

Beim Standarddruckziel öffnet `FILE` in einer interaktiven Sitzung ein GET-Feld für den Dateinamen. Eingabe übernimmt in der voreingestellten Ausrichtung `PS_TEST.0` oder `HP_TEST.0`. Programme können den Pfad auch direkt übergeben. Nach dem Schließen sind der ursprüngliche Bildschirm und sein Ausschnitt wieder aktiv. Linien, Bögen und Polygone enthalten in der PostScript-Datei Zeichenpfade. Rasteroperationen, Füllmuster und Bitmapschriften werden als horizontale Striche ausgegeben. Der PostScript-Stift druckt schwarz. Die Strichbreite wird in Zehntelpunkt angegeben. `PS_ROTATE(90)` schaltet auf Querformat.

`HP_SETUP()`, `HP_ROTATE()` und `HP_UNITS()` legen das HP-GL-Koordinatensystem fest. Ein Array mit acht Elementen liest oder ändert die horizontale und vertikale Auflösung, die beiden Eckpunkte der Plotterfläche und die Verschiebung des Ursprungs. NIL erhält den jeweiligen Wert. `HP_LTPAT()` wählt Linienmuster und Musterlänge. `HP_VS()` setzt die Stiftgeschwindigkeit. `HP_LNWIDTH()` gibt die Strichbreite für den LaserJet in Hundertstelmillimetern an. `HP_OPEN("LJIII_FILE")` schreibt HP-GL mit den Moduswechseln für den LaserJet. `PLOTTER`, `LPT1` und `LJIII` schreiben eine lokale Datei mit dem Programmnamen und der Endung `.hpgl`. Die Datei enthält Stiftwahl und Fahrbefehle. Mit `HPGL_SEND()` lassen sich zusätzliche HP-GL-Befehle in die geöffnete Datei schreiben. `LJ3_EJECT()` schreibt den Seitenwechsel für den LaserJet. Handshake und Status der physischen Schnittstellen setzen DOS-Hardware voraus. Der ältere Aufruf `LINE_WIDTH()` führt eine eigene Breitentabelle.

## Rasterdruck

`PRT_AREA()` und `PRT_SCREEN()` schreiben Rastergrafik als PostScript. Ohne Treiberauswahl oder Druckoptionen übernehmen sie die Bildschirmfarben. Für ein historisches Druckerprofil muss die eigene `PRX_TBL.BIN` im Arbeitsverzeichnis liegen. `PRT_LIST()` liefert die Zahl der Einträge. Ein zweiter Aufruf mit einem Array trägt die formatierten Druckerkennungen und Namen ein. `PRT_LOAD(kennung, ziel)` wählt den Eintrag und gibt bei Erfolg seine Kennung zurück. Fehlt die Tabelle, liefert `PRT_LIST()` NIL. Bei unbekannter Kennung liefert `PRT_LOAD()` null.

`PRT_HEADER()` schreibt Gerätenummer, Name, Auflösung und Optionen in ein Array mit bis zu 17 Elementen. `PRT_SCALE()` und `PRT_ASPECT()` setzen Maßeinheit und Seitenverhältnis. `PRT_OPTS()` legt Ausrichtung, Schattierung, Invertierung, Seitenvorschub und Reset-Flag fest. Ohne Seitenvorschub teilen sich aufeinanderfolgende Ausschnitte eine Seite. Jeder Ausschnitt erhält einen eigenen Grafikzustand. `PRT_COLORS()` bestimmt, welche Bildschirmfarben im Schwarzweißdruck erscheinen. `COLR_TABLE()` übersetzt Farbindizes. `SHAD_TABLE()` verwaltet achtzeilige Schraffuren oder PaintJet-Farbtripel. `SHAD_TABLE(@index, array)` liest eine Schraffur zurück. Der Rasterdruck verwendet die Auflösung des Profils und erzeugt auch für eine Zieldatei mit der Endung `.PRN` PostScript. Diese Datei lässt sich über das Drucksystem des Hosts ausgeben. `PRT_CHECK()` meldet, ob das Ziel beschreibbar ist. `PRT_ESCAPE(1)` bricht den nächsten Rasterdruck ab. Gerätespezifische Escape-Sequenzen und elektrische Schnittstellen der Originaldrucker liegen außerhalb des Host-Profils.

## Druck im Hintergrund

`MPRT_OPEN(breite, höhe)` erwartet Hundertstelzoll und liefert die Anzahl der Druckstreifen. Ein Streifen umfasst ganze Druckkopfdurchgänge. Für jeden Streifen wird `MPRT_SWATH(index)` aufgerufen, die ganze Zeichnung in Seitenkoordinaten gezeichnet und mit `MPRT_SCRN(100, 100, links, oben)` ausgegeben. Der Treiber sammelt die Streifen und schreibt eine Seite, sobald alle vorliegen. `MPRT_CLOSE()` stellt den ursprünglichen Bildschirm wieder her. Der Host unterstützt bis zu 16.777.216 logische Pixel pro Seite.

Die unveränderten Beispiele `C_EXAM07.PRG`, `C_EXAM7A.PRG` und `C_EXAM7B.PRG` erzeugten über ihre Druckmenüs eine Rasterseite, ein PostScript-Diagramm und eine HP-GL-Datei für den LaserJet. Ghostscript verarbeitete beide PostScript-Dateien.

Der DOS-Vergleich prüft Linienendpunkte in PostScript und HP-GL, Stiftnummer, Ausrichtung, Ausgabegerät, Druckerprofil aus einer synthetischen Tabelle, Schreiben und Lesen einer Schraffur sowie die Streifenmaße. Die Host-Tests prüfen außerdem mehrseitige Ausgabe, LaserJet-Moduswechsel, das Zusammensetzen der Druckstreifen und bei installiertem Ghostscript die Verarbeitung der PostScript-Datei. [Fall 133](../../referenz/dos/fall133/README.de.md) · [Host-Tests](../../tests/test_flipper_output.py)
