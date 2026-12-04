# RCOOP.LIB

[English](rcoop.md)

Mit `PLYPPER_LIBRARY_PROFILE=rcoop` führt Plypper ein Programm mit dem Verhalten der installierten RCOOP-Bibliothek aus. Die mitgelieferten Header `RCOOP.CH` und `REICOM.CH` verstehen dieselben Befehle. Dieses Beispiel startet den DBACCESS-Vergleich in einem temporären Verzeichnis. Dort liegen anschließend die erzeugte DBF und ihr Index. Das Prüfprogramm endet mit Status 7.

```sh
project=$PWD
work=$(mktemp -d)
python3 -m plypper compile -o "$work/check.ply" referenz/dos/fall155/CHECK.PRG
(cd "$work" && PYTHONPATH="$project" PLYPPER_LIBRARY_PROFILE=rcoop python3 -m plypper run check.ply)
```

Beide lokalen Installationen enthalten dieselbe RCOOP.LIB (SHA-256 `a31c840b14f8d1f91332216e29b968ef429f6dda440669b1695e28561730b2c3`). Die Bibliothek exportiert **174 Symbole aus elf Modulen**. Das Verzeichnis enthält die tatsächlichen Linkernamen mit den zehnstelligen Clipper-Kürzungen und den Moduleinstiegen. Beim frischen DOS-Lauf gleicht Fall 158 die Liste mit der Blinker-Linkerkarte ab. [Exportverzeichnis](../../referenz/dos/fall158/erwartet/EXPORTS.TXT)

| Modul | Exporte | DOS-Vergleich |
| --- | ---: | --- |
| DBACCESS | 24 | [Tabellen, Datensätze, Feldbeschreibungen, NTX-Erzeugung und Suche](../../referenz/dos/fall155/README.de.md) |
| ALT | 4 | [Ältere Klassen DBField und DBRecord](../../referenz/dos/fall155/README.de.md) |
| SCREEN / MENU | 14 / 10 | [Desktop, Fenster, VGA-Farben, Funktionstasten, Schaltflächen und Menüs](../../referenz/dos/fall156/README.de.md) |
| SYSTABLE / TREE | 26 / 6 | [Profile, Skripte, Systemtabellen und Registry-Bäume](../../referenz/dos/fall157/README.de.md) |
| USER / HELP | 6 / 19 | [Gespeicherte Benutzer, Berechtigungsstufen, Login und Kontexthilfe](../../referenz/dos/fall157/README.de.md) |
| NET / ERROR | 5 / 4 | [Netzwerkabfrage ohne Server und Fehlerobjekte](../../referenz/dos/fall158/README.de.md) · [Fehlerbehandlung und Protokoll](../../referenz/dos/fall159/README.de.md) |
| PROCS | 56 | [Headerbefehle, Konvertierungen, Konfiguration und INI-Export](../../referenz/dos/fall158/README.de.md) · [Dialoge, Druckerstatus, DBF-Transfer und Konfigurationseditor](../../referenz/dos/fall159/README.de.md) |

**Einsatz im Programm.** Eine Anwendung kann eigene Funktionen bereitstellen. Beim Linken der gesamten Bibliothek sind das unter anderem `FindSysTab`, `SelectColor` und `GetPrinter`. Das Profil bestimmt, welche Implementierung bei gemeinsamen Namen wie `Window()`, `Popup()` und `ErrorSys()` gilt. Der Compiler verarbeitet die Header beim Übersetzen. Die Laufzeit wählt beim Start das Bibliotheksprofil.

**Besonderheiten des Originals.** Der Konstruktor `View()` meldet `BASE/1133`. Bei den Indizes fallen zwei Setter auf denselben zehnstelligen Clipper-Namen. Fall 155 zeigt, wie sich der Schlüsselblock belegen und das erzeugte DBF-/NTX-Paar mit DOS austauschen lässt. Fall 157 tauscht Registry-Dateien mit Memo und 256 Byte breitem NTX-Schlüssel aus. Die NET-Vergleiche liefen ohne NetWare-Server. Der Druckertest misst die Parallelports des DOS-Emulators. [DBACCESS im Detail](../../referenz/dos/fall155/README.de.md) · [Registry im Detail](../../referenz/dos/fall157/README.de.md)

Alle fünf Fälle laufen mit `python3 referenz/programm.py fall155 fall156 fall157 fall158 fall159`. Für einen frischen DOS-Vergleich die [DOS-Umgebung](../../referenz/dos/README.de.md) einrichten, `RCOOP_ROOT` auf die Installation mit `LIB/{RCOOP,CT,SUPERCLS}.LIB` und `INCLUDE/{REICOM,RCOOP}.CH` setzen und `--dos` ergänzen. Die Originalbibliotheken und Originalheader für den DOS-Build kommen aus der lokalen Installation.
