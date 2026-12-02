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

DOSBox-X kompiliert und linkt beide Module. Zwei Tastensequenzen prüfen
den direkten Ausstieg mit `Esc` sowie den Menüpunkt **Self in block**.
Im zweiten Lauf wählt `Enter` den Menüpunkt aus, eine Pfeiltaste beendet
`WAIT`, und `Esc` verlässt das erneut angezeigte Menü. Die Hervorhebung
von **Self in block** bestätigt, dass die Pfeiltaste in `WAIT` ankam.
Plypper prüft zusätzlich vor der Tasteneingabe für `WAIT` die Ausgabe
`self:top = 2`.

In beiden Abläufen stimmen alle 2.000 VGA-Textzellen mit Zeichen und
Farbattributen beim Programmende sowie Compilerdiagnosen und Status 0
überein. Diagnose, Status und Bildschirmaufzeichnungen liegen im
angezeigten Laufordner. `--archive` akzeptiert einen anderen Pfad zum
Originalarchiv. Die Rahmen- und Löschbefehle sind zusätzlich in
[Fall 86](../fall86/README.de.md) geprüft.
