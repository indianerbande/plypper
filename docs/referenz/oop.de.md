# OOP.LIB

[English](oop.md)

Plischka verwendet OOP.LIB für Desktop, Menüs, Fenster und Eingabedialoge. Der DOS-Build bindet den CTGR-Fenstertreiber und anschließend die Bibliotheken Clipper, CT, OOP, SuperClass und TPC in dieser Reihenfolge ein. Plyppers OOP-Profil stellt alle 62 öffentlichen Funktionen und Klassen der installierten Bibliothek bereit. Das mitgelieferte `OOP.CH` übersetzt die Befehle für Desktop, Popup, Meldungen und Systeminitialisierung.

```sh
PLYPPER_LIBRARY_PROFILE=oop python3 -m plypper run app.ply
```

Unter PowerShell vor dem Start `$env:PLYPPER_LIBRARY_PROFILE = "oop"` setzen. Ohne die Variable öffnet `EINGABE()` den bedienbaren Eingabedialog von Plypper. Mit dem Wert `tpc` verwendet das Programm den Dialog und die Parameterreihenfolge von TPC. [TPC-Profil](tpc.de.md)

Plypper zeichnet Kopf- und Fußzeile des Desktops wie das archivierte Plischka-Programm `ROHR.EXE` in die erste und letzte Zeile. Für das Verhalten der separat installierten `OOP.LIB` zusätzlich `PLYPPER_OOP_DESKTOP=installed` setzen. In dieser Version schreiben `Desktop:Show()` und `:Refresh()` ab der aktuellen Cursorposition. Der DOS-Vergleich wählt diese Variante automatisch. [Desktop-Vergleich](../../referenz/dos/fall152/README.de.md)

## Der Lagerfilter

Bei **Lager → Ja** ruft das Originalprogramm `Eingabe(Space(10),,10,"Filter setzen","Geben Sie die Nennweite an!")` auf. In einem neuen Objekt wendet `KeyInput():NewKeyInput(...)` die Funktion `ALLTRIM()` auf das Feld `Value` an, während es noch `NIL` enthält. Der Standardfehlerblock meldet `BASE/2022`, bevor ein Filterwert eingegeben werden kann. Fall 148 ruft den Konstruktor und die Funktion auf und fängt den Fehler mit einem Clipper-Fehlerblock ab. [Prüfprogramm](../../referenz/dos/fall148/CHECK.PRG) · [DOS-Sollwerte](../../referenz/dos/fall148/erwartet/RESULT.TXT)

Ein Clipper-Fehlerblock kann die Initialisierung abbrechen oder einen Ersatzwert liefern. Fall 148 prüft die Instanzfelder für beide Verläufe, zwei unabhängige Instanzen, eine Objektkopie und Vorgaben, die in Referenzparameter zurückgeschrieben werden. Ein Aufruf von `:Hide()` vor dem Erzeugen des Fensters meldet `BASE/1004`. Nach `MakeSystem()` prüft der Fall mit einem programmeigenen `ReadModal()` die GET-Position, den editierbaren Wert und das Wiederherstellen des Bildschirms. Der reguläre Aufruf des Lagerfilters endet bereits vor `:Read()`. [Fall 148](../../referenz/dos/fall148/README.de.md)

`X2C(xWert)` wandelt Werte für diese Dialoge in Text um. Bei Zeichenfolgen bleiben Leerzeichen am Anfang und Ende erhalten. Für Datumswerte gilt das aktuelle Datumsformat, für logische Werte lautet das Ergebnis `"T"` oder `"F"`. Beispielsweise liefert `X2C(NIL)` den Text `"NIL"`, `X2C({1, 2})` den Text `"[...]"` und `X2C(KeyInput())` eine leere Zeichenfolge. [Eingabe und Konvertierung](../../plypper/oop_input.py) · [DOS-Ausgabe](../../referenz/dos/fall148/erwartet/RESULT.TXT)

Das Programm in Fall 154 verwendet den originalen GET-Editor. Die Tasten X, Y und Enter ergeben mit dem Picture `!!!!!` den Wert `XY`. Zwei VGA-Aufnahmen vergleichen das Feld in den Farben der Anwendung und den wiederhergestellten Bildschirm. [GET-Editor und Treiber](../../referenz/dos/fall154/README.de.md)

Sieben Anwendungsabläufe wurden mit der archivierten `ROHR.EXE` verglichen. Die Lagerliste, der Fehlerpfad des Filters, Speichern und Abbrechen einer Preisänderung sowie Anlegen, Löschen und Behalten eines Artikels ergaben insgesamt 50 bytegleiche VGA-Aufnahmen. Die DBF-Kopien enthielten nach jedem Lauf die erwarteten Datensätze und Preise.

## Exportierte Namen

Die beiden Installationskopien von `OOP.LIB` haben die SHA-256-Prüfsumme `61e8ce40fbb08c75007b87ac9616889860e2b8c3d2599a25cffa79ffc978466c`. Beide enthalten ein Intel-OMF-Modul namens `OOP` mit 62 eindeutigen öffentlichen Symbolen in seinen `PUBDEF`-Einträgen. Die Blinker-Map aus Fall 148 enthält dieselben 62 Namen. Zur Kontrolle nach einem neuen DOS-Lauf in `CHECK.MAP` unter *Overlays* die Zeilen mit Modul `OOP` und dem Wert 1 in der Spalte `Pubs` auswählen. Die Tabelle verwendet die Schreibweise der Bibliothek. Der Name `DelExtension` aus dem Quelltext erscheint beispielsweise als `DELEXTENSI`. Nachrichten an ein Objekt, etwa `:NewKeyInput()`, werden getrennt von diesen Exporten gezählt. [Linker-Einstellungen des DOS-Vergleichs](../../referenz/dos/fall148/programm.lnk)

| DOS-Vergleich | Exportierte Namen |
| --- | --- |
| [Eingabe und Typdarstellung](../../referenz/dos/fall148/README.de.md) | `KEYINPUT`, `EINGABE`, `X2C` |
| [Pfade und Typumwandlung](../../referenz/dos/fall149/README.de.md) | `DELPATH`, `DELEXTENSI`, `DELLASTDIR`, `CVT2CHAR`, `CVT2NUM` |
| [Dateiauswahl und Laufwerke](../../referenz/dos/fall150/README.de.md) | `NCWINDOW`, `BAR2FILE`, `FILESASBAR`, `PREPNAME`, `MARKFILES`, `NAMEOF`, `UPRIGHT`, `GETMEDIA`, `FORUPDATE` |
| [Tabellen, Datensätze und Ressourcen](../../referenz/dos/fall151/README.de.md) | `DATABASE`, `RECORD`, `TBARRAY`, `COLORTYPE`, `SKIPFUNCTI`, `AMAX`, `ATRIM`, `TBCONTROL`, `ADDFIELDS`, `CHANGEFIEL`, `HASFIELD`, `COMPSTRUCT`, `RESOURCE`, `RESOURCEFI` |
| [Menüs, Fenster und Dialoge](../../referenz/dos/fall152/README.de.md) | `BUTTONMENU`, `BUTTON`, `MULTIMENU`, `PROGRESS`, `PROMPT`, `PROMPTMENU`, `DESKTOP`, `WINDOW`, `MESSAGE`, `DECISION`, `JANEIN`, `FENSTER`, `POPUP`, `WAITFORKEY`, `MENUMASK` |
| [System, Farben und Palette](../../referenz/dos/fall153/README.de.md) | `MAKESYSTEM`, `SYSTEM`, `SYSTEMSET`, `ISSUPERVIS`, `SETSUPERVI`, `UNSETSUPER`, `SETSVPASSW`, `COLORS`, `SWAPCOLORS`, `BLINKCOLOR`, `MENUCOLORS`, `KANTE`, `KANTENFARB`, `PALETTE`, `RGB2STRING`, `SETCOLREG` |

Ein neuer Lauf von Fall 150 prüft die Exportliste erneut gegen die Blinker-Map. Gleichnamige Funktionen wie `UPRIGHT()`, `GETMEDIA()`, `MENUMASK()`, `FORUPDATE()` und `POPUP()` verwenden im OOP-Profil die OOP-Implementierung. Für den DOS-Vergleich von `POPUP()` steht OOP vor CLIPPER in der Linkreihenfolge. Mit CLIPPER an erster Stelle wird ein anderer Anbieter dieses Symbols ausgewählt. [Exportliste](../../referenz/dos/fall150/erwartet/EXPORTS.TXT) · [Linker-Einstellungen](../../referenz/dos/fall152/programm.lnk)
