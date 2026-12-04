# OOP.LIB

[English](oop.md)

Plischka verwendet OOP.LIB für Desktop, Menüs, Fenster und Eingabedialoge. Der DOS-Build bindet den CTGR-Fenstertreiber und anschließend die Bibliotheken Clipper, CT, OOP, SuperClass und TPC in dieser Reihenfolge ein. In Plypper lässt sich das Eingabeverhalten der installierten Bibliothek mit dem OOP-Profil nachvollziehen.

```sh
PLYPPER_LIBRARY_PROFILE=oop python3 -m plypper run app.ply
```

Unter PowerShell vor dem Start `$env:PLYPPER_LIBRARY_PROFILE = "oop"` setzen. Ohne die Variable öffnet `EINGABE()` den bedienbaren Eingabedialog von Plypper. Mit dem Wert `tpc` verwendet das Programm den Dialog und die Parameterreihenfolge von TPC. [TPC-Profil](tpc.de.md)

## Der Lagerfilter

Bei **Lager → Ja** ruft das Originalprogramm `Eingabe(Space(10),,10,"Filter setzen","Geben Sie die Nennweite an!")` auf. In einem neuen Objekt wendet `KeyInput():NewKeyInput(...)` die Funktion `ALLTRIM()` auf das Feld `Value` an, während es noch `NIL` enthält. Der Standardfehlerblock meldet `BASE/2022`, bevor ein Filterwert eingegeben werden kann. Fall 148 ruft den Konstruktor und die Funktion auf und fängt den Fehler mit einem Clipper-Fehlerblock ab. [Prüfprogramm](../../referenz/dos/fall148/CHECK.PRG) · [DOS-Sollwerte](../../referenz/dos/fall148/erwartet/RESULT.TXT)

Ein Clipper-Fehlerblock kann die Initialisierung abbrechen oder einen Ersatzwert liefern. Fall 148 prüft die Instanzfelder für beide Verläufe, zwei unabhängige Instanzen, eine Objektkopie und Vorgaben, die in Referenzparameter zurückgeschrieben werden. Ein Aufruf von `:Hide()` vor dem Erzeugen des Fensters meldet `BASE/1004`. Nach `MakeSystem()` prüft der Fall mit einem programmeigenen `ReadModal()` die GET-Position, den editierbaren Wert und das Wiederherstellen des Bildschirms. Der reguläre Aufruf des Lagerfilters endet bereits vor `:Read()`. [Fall 148](../../referenz/dos/fall148/README.de.md)

`X2C(xWert)` wandelt Werte für diese Dialoge in Text um. Bei Zeichenfolgen bleiben Leerzeichen am Anfang und Ende erhalten. Für Datumswerte gilt das aktuelle Datumsformat, für logische Werte lautet das Ergebnis `"T"` oder `"F"`. Beispielsweise liefert `X2C(NIL)` den Text `"NIL"`, `X2C({1, 2})` den Text `"[...]"` und `X2C(KeyInput())` eine leere Zeichenfolge. [Eingabe und Konvertierung](../../plypper/oop_input.py) · [DOS-Ausgabe](../../referenz/dos/fall148/erwartet/RESULT.TXT)

## Exportierte Namen

Die beiden Installationskopien von `OOP.LIB` haben die SHA-256-Prüfsumme `61e8ce40fbb08c75007b87ac9616889860e2b8c3d2599a25cffa79ffc978466c`. Beide enthalten ein Intel-OMF-Modul namens `OOP` mit 62 eindeutigen öffentlichen Symbolen in seinen `PUBDEF`-Einträgen. Die Blinker-Map aus Fall 148 enthält dieselben 62 Namen. Zur Kontrolle nach einem neuen DOS-Lauf in `CHECK.MAP` unter *Overlays* die Zeilen mit Modul `OOP` und dem Wert 1 in der Spalte `Pubs` auswählen. Die Tabelle verwendet die Schreibweise der Bibliothek. Der Name `DelExtension` aus dem Quelltext erscheint beispielsweise als `DELEXTENSI`. Nachrichten an ein Objekt, etwa `:NewKeyInput()`, werden getrennt von diesen Exporten gezählt. [Linker-Einstellungen des DOS-Vergleichs](../../referenz/dos/fall148/programm.lnk)

| Abdeckung | Exportierte Namen |
| --- | --- |
| Direkter DOS-Vergleich für Eingabekonstruktor, Lagerfilter-Aufruf und Wertkonvertierung | `KEYINPUT`, `EINGABE`, `X2C` |
| In DOS-Vergleichen von Plischkas Menüs, Lagerliste und Artikelbearbeitung verwendet | `MAKESYSTEM`, `DESKTOP`, `PROMPTMENU`, `JANEIN`, `DECISION`, `WINDOW` |
| Meldungsfenster und Wartefunktion der OOP-Laufzeit vorhanden | `MESSAGE`, `WAITFORKEY` |
| Gleichnamige TPC-Funktion vorhanden, OOP-Vergleich offen | `UPRIGHT`, `GETMEDIA`, `MENUMASK`, `FORUPDATE`, `POPUP` |
| Offen · Menüs, Schaltflächen, Rahmen und Farben | `BUTTONMENU`, `BUTTON`, `KANTE`, `KANTENFARB`, `COLORS`, `SWAPCOLORS`, `BLINKCOLOR`, `MENUCOLORS`, `MULTIMENU`, `FENSTER`, `PALETTE`, `RGB2STRING`, `SETCOLREG`, `PROGRESS`, `PROMPT` |
| Offen · Dateiauswahl, Namen und Konvertierung | `NCWINDOW`, `DELLASTDIR`, `BAR2FILE`, `FILESASBAR`, `PREPNAME`, `MARKFILES`, `NAMEOF`, `DELEXTENSI`, `DELPATH`, `CVT2CHAR`, `CVT2NUM` |
| Offen · Datenbanken, Datensätze, Arrays und Tabellenfunktionen | `DATABASE`, `RECORD`, `TBARRAY`, `COLORTYPE`, `SKIPFUNCTI`, `AMAX`, `ATRIM`, `TBCONTROL`, `ADDFIELDS`, `CHANGEFIEL`, `HASFIELD`, `COMPSTRUCT` |
| Offen · Ressourcen und Systemeinstellungen | `RESOURCE`, `RESOURCEFI`, `SYSTEM`, `ISSUPERVIS`, `SETSUPERVI`, `UNSETSUPER`, `SETSVPASSW`, `SYSTEMSET` |

Die Plischka-Vergleiche prüfen einzelne Nachrichten und Aufrufreihenfolgen. Der Lauf **Lager** vergleicht acht Bildschirme mit jeweils 2.000 VGA-Textzellen, darunter beide markierten Antworten auf die Filterfrage, die Navigation durch die Artikelliste und den Beenden-Dialog. Weitere Läufe prüfen auf DBF-Kopien das Speichern eines Preises, den Abbruch einer Änderung sowie das Anlegen und Löschen eines Artikels. Weitere Nachrichten und Parameterkombinationen sind offen. [Objektmethoden](../../plypper/oop.py) · [Eingabevergleich](../../referenz/dos/fall148/README.de.md)
