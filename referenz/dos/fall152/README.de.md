# Fall 152 · OOP-Menüs, Fenster und Dialoge

[English](README.md)

Das Prüfprogramm vergleicht die Bibliotheken im expliziten OOP-Profil. Der Linker durchsucht `OOP.LIB` vor `CLIPPER.LIB`, damit auch der Aufruf von `Popup()` den Export aus OOP erreicht. Er erzeugt intern ein Promptmenü und liefert `NIL`. Bei der umgekehrten Reihenfolge löst der DOS-Linker den Namen im Clipper-Modul `_MENU` auf und der Aufruf liefert ein Objekt. [Linkerdatei](programm.lnk)

Die 90 Ausgabezeilen prüfen den Zustand der Objekte, Rückgabewerte, Standardargumente per Referenz und Fehler beim Aufruf vor der Initialisierung. Dazu gehören die Eingaben über Pfeiltasten, die gesperrte Auswahl eines inaktiven Prompts, die Auswahl per Anfangsbuchstabe mit Enter und der Abbruch per Escape. Im Popup-Menü bezeichnet `Vertical=.T.` eine waagerechte Reihe von Prompts. [Prüfprogramm](CHECK.PRG) · [DOS-Ausgabe](erwartet/RESULT.TXT)

Die Bilddatei enthält 17 aufeinanderfolgende VGA-Textbildschirme. Jeder Bildschirm besteht aus 2.000 Zeichen mit je einem Farbattribut. Der Vergleich erfasst die Darstellung von Desktop, Fenster, normalem und gedrücktem Button, ButtonMenu, Prompt, PromptMenu, MultiMenu, Message und Fortschrittsanzeige sowie die Funktionsaufrufe `Fenster()` und `MenuMask()`. Bei `Desktop:Show()` und `:Refresh()` beginnt die Ausgabe der installierten OOP.LIB an der aktuellen Cursorposition. Beim Erreichen der rechten unteren Zelle überschreiben weitere Ausgaben diese Zelle. [DOS-Bildschirme](erwartet/SCREENS.BIN)

Das archivierte Plischka-Programm `ROHR.EXE` verwendet andere Aufrufe zur Cursorpositionierung in diesen beiden Methoden. Es zeigt Kopf- und Fußzeile in der ersten und letzten Zeile. Plypper verwendet für Anwendungen diese Darstellung. Der Referenzlauf setzt `PLYPPER_OOP_DESKTOP=installed` und vergleicht die Darstellung der installierten Bibliothek.

Der gespeicherte Vergleich läuft mit `python3 referenz/programm.py fall152`. Für den neuen DOS-Vergleich `OOP_ROOT` auf die Installation mit `LIB/OOP.LIB` und `OBJ/CTGR.OBJ` setzen und `python3 referenz/programm.py --dos fall152` ausführen. [Referenzumgebung](../fall148/README.de.md)
