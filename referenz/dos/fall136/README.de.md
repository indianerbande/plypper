# Fall 136 – Fenster mit der Tastatur verschieben

[English](README.md)

Mit aktivierter Rollen-Taste verschieben die Pfeiltasten das ausgewählte Fenster. `WSETMOVE(.F.)` gibt die Tasten an das Programm weiter. `WMOVE()` kann das Fenster weiterhin verschieben. `WSETMOVE()` meldet die aktuelle Freigabe, beim Setzen liefert die Funktion den vorherigen Zustand.

`WSTEP(3,4)` stellt drei Zeilen und vier Spalten pro Tastendruck ein. Im getesteten 25×80-Modus akzeptiert das Original auch `(0,0)` und `(24,79)`. Für gültige Werte liefert es die Nummer des ausgewählten Fensters, auch für das Basisfenster 0. Bei fehlenden, negativen oder zu großen Werten liefert es −1. Bild auf verschiebt das Fenster im Beispiel um drei Zeilen nach oben und acht Spalten nach rechts. Escape stellt die Position vom Beginn der aktuellen Bewegung wieder her. Ein erneuter Druck auf Rollen beendet den Modus.

Der DOSBox-X-Lauf speist die Druck- und Loslasscodes in den emulierten Tastaturcontroller ein. So erreichen die Tasten den originalen Fenstertreiber `CTUS.OBJ`. Derselbe Ablauf läuft mit Plyppers Terminaleingabe. Verglichen werden die von `INKEY()` zurückgegebenen Tasten und die Koordinaten nach jeder Gruppe. In der IDE und im Tk-Fenster kann man Rollen direkt drücken. In einem Terminal, das die Taste lokal abfängt, kann das Programm den Zustand mit `KSETSCROLL()` setzen.

```sh
python3 referenz/programm.py fall136
python3 referenz/programm.py --dos fall136
```
