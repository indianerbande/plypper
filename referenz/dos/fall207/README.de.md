# Fall 207 · BASECLS · Mausklicks und Ereigniswarteschlange

[English](README.md) · [BASECLS-Referenz](../../../docs/referenz/basecls.de.md)

Der Test spielt 16 Zeigerschritte ein. In DOSBox-X laufen sie über SDL2 und den emulierten DOS-Maustreiber zum originalen `BASECLS.LIB`. Plypper erhält dieselbe Folge über den Zeiger-Handler seines Textterminals. Der Vergleich prüft die aktuelle Mausposition, die gedrückten Tasten, die Koordinaten des letzten entnommenen Ereignisses sowie alle Codes aus der Warteschlange.

Die linke Taste liefert beim Drücken und Loslassen die Codes 2 und 4, die rechte Taste 8 und 16. Bewegung und mittlere Taste ändern den Mauszustand ohne Warteschlangeneintrag. Der Test schaltet die Warteschlange mit `MouEvent(0)` aus und mit `MouEvent(1)` wieder ein. Auch `MouStart(2)` erfasst im Original beide Tasten. `MouStop()` beendet die Erfassung und setzt die aktuelle Position in die Bildschirmmitte.

```sh
python3 referenz/basecls_runtime.py mouse
python3 referenz/basecls_runtime.py --dos mouse
```

Der frische DOS-Vergleich verwendet einen SDL2-Build von DOSBox-X, `cc` und `sdl2-config`. Die Ereignisse werden in einem fensterlosen Testlauf eingespielt. Der aufgezeichnete Vergleich benötigt Python und Plypper.
