# Fall 131 · Flipper-CAD

[English](README.md)

Prüft Ebenenverwaltung, Objektbeschreibungen und Vektoren, Markieren, Maustreffer, Kopieren und Zwischenablage. `FROMDOS.CAD` und `FROMHOST.CAD` enthalten eine Gruppe aus einer Kurve mit zwei Radien, Text und einem Polygonzug. Die Dateien wurden getrennt mit Original-Flipper und Plypper erzeugt. Der Hosttest erstellt die Hostdatei erneut. Der Referenzfall liest beide Dateien und zerlegt die Gruppe.

```sh
python3 referenz/programm.py fall131
```

Ein frischer DOS-Lauf verwendet die in Fall 125 beschriebene Werkzeugkette und liest beide Dateien mit der Originalbibliothek. [Werkzeugkette](../fall125/README.de.md) · [Ausgabe](erwartet/RESULT.TXT) · [CAD-Referenz](../../../docs/referenz/flipper-cad.de.md)
