# REICOM.LIB

[English](reicom.md)

`PLYPPER_LIBRARY_PROFILE=reicom` wählt beim Start die installierte REICOM-Bibliothek. WCL 3.2 und der zugehörige Faxserver führen sie in ihren Linkerdateien auf. `#include "REICOM.CH"` aktiviert beim Übersetzen die Headerbefehle. Das Laufzeitprofil wird getrennt davon gewählt.

## Exporte und Unterschiede zu RCOOP

Die beiden archivierten REICOM-Installationen enthalten dieselbe Datei (SHA-256 `4d448bd9609ab94c4153183bf771c05dd243a0d7fff3d600c87b8b9c41dc6246`). Die öffentlichen Definitionen des OMF-Objektmoduls `REICOM` ergeben **44 Linkersymbole**. Fall 160 gleicht das Inventar bei jedem frischen DOS-Lauf mit der Blinker-Map ab. Die sieben Gruppen in der Tabelle tragen die Namen der öffentlichen Einstiegsprozeduren. Lange Funktionsnamen sind in der Map auf zehn Zeichen gekürzt. [REICOM-Inventar](../../referenz/dos/fall160/erwartet/EXPORTS.TXT) · [RCOOP-Inventar](../../referenz/dos/fall158/erwartet/EXPORTS.TXT)

**37 Funktionsnamen sind beiden Bibliotheken gemeinsam.** Die sieben Einstiege `RCMENU`, `RCPRINT`, `RCSCREEN`, `RCSTRING`, `RCADD`, `RCSYSDB` und `RCDB` kommen nur im REICOM-Inventar vor und liefern dort NIL. RCOOP hat 137 weitere Linkernamen. Welches Profil ein Altprogramm braucht, lässt sich an dessen Linkerdatei erkennen.

| Einstieg | Öffentliche Funktionen | DOS-Vergleich |
| --- | --- | --- |
| RCMENU | PopUp, PopUp2, MenuColor | [Menüauswahl und Farben](../../referenz/dos/fall160/README.de.md) |
| RCPRINT | CheckPrn | [Druckerstatus](../../referenz/dos/fall161/README.de.md) |
| RCSCREEN | Flagge, ColorDef, ShadowBox, Eingabe, JaNein, WaitForKey, Taste, ForUpdate, MenuMask, ShowError, Nachfrage | [Dialoge, Tasten und VGA-Bilder](../../referenz/dos/fall161/README.de.md) |
| RCSTRING | Upright, DelExt, Extension | [Zeichentabelle und Referenzparameter](../../referenz/dos/fall163/README.de.md) |
| RCADD | ConvertX2C, Kante, KantenFarbe, LeadingZero, Logical | [Typumwandlungen und Rahmen](../../referenz/dos/fall163/README.de.md) |
| RCSYSDB | SetupVar, SetupArray, SDBUse, SysDBName, SysNTXName, SDBClose, SysDBReorg, CheckSysDB, IndexExpression, Add2SysDB, EditSysDB, WriteAsINI | [Konfiguration, Editor und INI](../../referenz/dos/fall162/README.de.md) |
| RCDB | DBAddFields, DBTransfer | [DBF-Erweiterung und Datenübernahme](../../referenz/dos/fall162/README.de.md) |

Im selben Menüprogramm liefern beide DOS-Bibliotheken identische VGA-Zellen. Eine über F2 gebundene Funktion kann die Fassungen an der gemeldeten Aufrufstelle unterscheiden. REICOM meldet `POPUP(128)` und `POPUP2(229)`, RCOOP meldet `POPUP(103)` und `POPUP2(204)`. Die getrennten Sollwerte halten diese Unterschiede fest. [Prüfprogramm und Ergebnisse](../../referenz/dos/fall160/README.de.md)

Der Headerbefehl `VARIABLE` verwendet `Add2SysDB()` aus REICOM. Die Objektbefehle `NEW BARMENU`, `NEW POPUP` und `NEW PROMPT` benötigen zusätzliche Klassenfabriken wie `Bar()`, `PopupMenu()` und `Prompt()`. Diese Fabriken gehören zum RCOOP-Inventar. [Headervergleich](../../referenz/dos/fall158/README.de.md)

Nach dem Anhängen eines Schlüssels kann die physische Belegung einer IDX-Seite unter DOS und Plypper abweichen. Suchergebnisse und Lesereihenfolge stimmen überein. Nach `SysDBReorg()` ist auch die geprüfte IDX-Datei bytegleich. [Dateivergleich](../../referenz/dos/fall162/README.de.md)

**Praxisprüfung mit WCL 3.2.** Ein separater Lauf führte das unveränderte Modul `WCL71.PRG` mit zwei synthetischen Reedereien aus. Der Treiber stellte fünf WCL-Funktionen für Datenzugriff, Auswahl und Anzeige bereit und brach die Auswahl ab. Das Original öffnete den REICOM-Dialog `Nachfrage()` und übernahm den ersten Eintrag im Index, den physischen Datensatz 2. Die elf Ausgabezeilen, das aktive Dialogbild und alle drei erzeugten NTX-Dateien stimmten zwischen DOS und Plypper bytegenau überein.

## Ausführen

Aus dem Repository-Stamm prüft dieser Befehl die vier Fälle mit gespeicherten DOS-Ergebnissen.

```sh
python3 referenz/programm.py fall160 fall161 fall162 fall163
```

Für einen neuen DOS-Lauf die [DOS-Umgebung](../../referenz/dos/README.de.md) einrichten, `REICOM_ROOT` auf die Installation mit `LIB/REICOM.LIB`, `LIB/CT.LIB` und `INCLUDE/REICOM.CH` setzen und `--dos` ergänzen. Für den direkten Menüvergleich wird zusätzlich die RCOOP-Installation benötigt. Liegt sie getrennt, gibt `RCOOP_ROOT` ihren Pfad an. Der REICOM-Build verwendet die Linkerreihenfolge REICOM, CLIPPER, CT. [Linkerdatei](../../referenz/dos/fall160/programm.lnk)
