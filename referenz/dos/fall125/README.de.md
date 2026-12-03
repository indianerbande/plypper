# Fall 125 · Flipper 5.0

[English](README.md)

Dasselbe Clipper-Prüfprogramm läuft mit der Originalbibliothek und in Plypper. Es vergleicht BIOS-Modi, Auflösungen, ausgewählte Pixel, XOR, alle elf Linien- und Füllmuster, Ausschnittkoordinaten, die Wiederherstellung gesicherter Ausschnitte, Bildkopien, Diagrammdaten und automatische Achsengrenzen. Der Lauf prüft auch, dass `PLOT()` die Grafik öffnet und das Programm im Textmodus endet.

```sh
python3 referenz/programm.py fall125
```

Für einen neuen DOS-Vergleich verweist `FLIPPER_ROOT` auf das Verzeichnis mit den Originaldateien `FLIP5.LIB` und `CLIP50.LIB`. `FLIPPER_CLIPPER_ROOT` verweist auf eine Clipper-Toolchain mit `BIN/CLIPPER.EXE`, `ETC/BLINKER.EXE` und den Clipper- und C-Laufzeitbibliotheken in `LIB`. Die Referenz entstand mit CA-Clipper 5.3, Blinker und DOSBox-X im Modus `svga_s3`.

```sh
python3 referenz/programm.py --dos fall125
```

Der Test vergleicht `RESULT.TXT` bytegenau und prüft Compilerdiagnosen und Programmstatus. [Prüfprogramm](CHECK.PRG) · [Aufgezeichnete Referenzwerte](erwartet/RESULT.TXT) · [Flipper-Referenz](../../../docs/referenz/flipper.de.md)
