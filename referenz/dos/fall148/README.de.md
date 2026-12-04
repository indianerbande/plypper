# Fall 148 · OOP.LIB-Eingabe und Plischkas Lagerfilter

[English](README.md)

Das Prüfprogramm linkt die installierte OOP-Bibliothek in der Reihenfolge von Plischka. Die erzeugte DOS-Map ordnet `KEYINPUT`, `EINGABE` und `X2C` dem Modul OOP zu. Das Programm führt denselben `EINGABE()`-Aufruf mit fünf Argumenten wie der Lagerfilter aus und ruft den Konstruktor zusätzlich direkt auf. Der Originalkonstruktor liest `Self:Value`, während das Feld noch `NIL` enthält. Der darauf folgende Aufruf von `ALLTRIM()` löst vor dem Öffnen des Fensters `BASE/2022` aus.

Die 69 Ergebniszeilen erfassen folgende Eigenschaften.

- Ein neues `KEYINPUT`-Objekt hat zwölf uninitialisierte Felder. Der externe Schreibzugriff auf `oWindow` liefert `"protected"`, und `Read()` auf der frischen Instanz löst beim Bestimmen der Überschriftenbreite `BASE/1111` aus. Beim Abbruch des Konstruktors mit `Break(e)` sind Koordinaten, Überschrift, Meldung und Eingabemaske bereits gesetzt. Eine zweite Instanz behält ihre eigenen Feldwerte.
- Das Fehlerobjekt enthält `ALLTRIM`, den Untercode 2022 und ein Argumentarray mit einem einzelnen `NIL`. Liefert der Fehlerblock einen Ersatztext, läuft der Aufruf weiter und `ALLTRIM(NIL)` ergibt `NIL`. Das Prüfprogramm misst dies direkt und am Feld `Original` des Konstruktors.
- Bei vorbelegtem `Value` gibt der Konstruktor sofort dieselbe Instanz zurück. Eine mit `OClone()` erstellte Kopie lässt sich unabhängig ändern. Der Vergleich prüft auch die Standardwerte in per Referenz übergebenen Variablen und die Umwandlung von acht Werttypen durch `X2C()`.
- `Hide()` vor dem Erstellen des Fensters führt zu `BASE/1004`. `Read()` ohne `oSystem` führt zu `BASE/1003`. Nach `MakeSystem()` und mit zurückkehrendem Fehlerblock erfasst das Programm Position, Eingabemaske, Farben, Name und Anfangswert des GET. Es ändert den Feldinhalt über dessen Codeblock, prüft den getrimmten Rückgabewert sowie den durch `Hide()` wiederhergestellten Bildschirm.

Das PRG stellt ein eigenes `ReadModal(aFields)` bereit, das den aktiven GET ausliest und seinen Feldwert setzt. Damit lassen sich die Schritte der ausgelieferten OOP-Methoden vor und nach dem modalen Editor einzeln prüfen. Eine separate DOSBox-X-Probe mit dem originalen Clipper-Editor und `CTGR.OBJ` lief in CPU-Interrupt 6. Der Test deckt die GET-Schnittstelle, das Öffnen und Schließen des Fensters und die Rückgabe ab. Fall 154 prüft den originalen GET-Editor mit dem Clipper-5.3-Treiber `CTUS.OBJ` und Tastatureingaben über den DOS-Tastaturcontroller. [Tastaturvergleich](../fall154/README.de.md)

Den gespeicherten Vergleich startet `python3 referenz/programm.py fall148`. Für einen neuen DOS-Lauf benötigt die Clipper-Referenzumgebung unter `OOP_ROOT` die Dateien `LIB/OOP.LIB`, `LIB/CT.LIB`, `LIB/SUPERCLS.LIB`, `LIB/TPC.LIB` und `OBJ/CTGR.OBJ`. Der Befehl lautet `python3 referenz/programm.py --dos fall148`. Die SHA-256-Prüfsumme der OOP-Referenzbibliothek ist `61e8ce40fbb08c75007b87ac9616889860e2b8c3d2599a25cffa79ffc978466c`. [Prüfprogramm](CHECK.PRG) · [DOS-Ausgabe](erwartet/RESULT.TXT)
