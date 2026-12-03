# Fall 82 – Unverändertes Class(y)-Beispiel HERITEST

[English](README.md)

Der Referenzlauf liest `HERITEST.PRG` und `HTBOX.PRG` aus dem lokalen
Class(y)-2.4b-Archiv `class24b.zip`. Die SHA-256-Prüfung sichert die
unveränderten Originalbytes für beide Compiler. Die Einrichtung von
CA-Clipper 5.3 Intl., Class(y) 2.4b und Blinker 6 entspricht [Fall 60](../fall60/README.de.md).

```sh
python3 referenz/classy_beispiel.py --dos-only
python3 referenz/classy_beispiel.py
```

DOSBox-X kompiliert und linkt beide Module. Fünf Tastensequenzen prüfen
den direkten Ausstieg mit `Esc` sowie die Menüpunkte **Self in block**,
**Scalar classes**, **Class variables** und **Class objects**.
Bei den Menüpunkten wählt `Enter` den Eintrag aus,
eine Pfeiltaste beendet `WAIT`, und `Esc` verlässt das Menü. Die
Hervorhebung des jeweiligen Eintrags bestätigt, dass `WAIT` die
Pfeiltaste übernommen hat. Vor der Tasteneingabe prüft Plypper zusätzlich
`self:top = 2`, die Tabelle mit Klassenkennungen und Typnamen,
die Werte der Klassenvariablen oder den Vergleich der Klassenobjekte.

In allen fünf Abläufen stimmen alle 2.000 VGA-Textzellen mit Zeichen und
Farbattributen beim Programmende sowie Compilerdiagnosen und Status 0
überein. Diagnose, Status und Bildschirmaufzeichnungen liegen im
angezeigten Laufordner. `--archive` akzeptiert einen anderen Pfad zum
Originalarchiv. Die Rahmen- und Löschbefehle sind zusätzlich in
[Fall 86](../fall86/README.de.md) geprüft.
