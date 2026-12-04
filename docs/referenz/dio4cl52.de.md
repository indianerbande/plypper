# DIO4CL52.LIB für WCL 3.1

[English](dio4cl52.md) · [DIO4CL53 für WCL 3.2](dio4cl53.de.md) · [DIOLIB52 aus WCL 3.0](diolib52.de.md)

Das Profil `dio4cl52` unterstützt die 158 Clipper-Einstiegspunkte der mit WCL 3.1 archivierten Bibliothek. Das Exportinventar enthält 161 öffentliche Symbole in 17 Modulen. Drei davon sind interne C-Hilfssymbole. Das geprüfte Archiv hat den SHA-256-Wert `0dbf35dd6780d65a2effa68a74debec37f256acd9121b5a8c715b6d8090b1fd5`. [Exportinventar](../../referenz/dos/fall168/erwartet/EXPORTS.TXT)

## Programm bauen und ausführen

61 Einstiegspunkte stehen ohne Originalquellen bereit. Dazu gehören die Fenster, Farben und Datumsumrechnungen des nativen DIO-Profils, alle fünf zusätzlichen Exporte, `MenuInit()`, `NumOn()` und `NumOff()`. Der Menütest lässt sich damit direkt bauen und ausführen.

```sh
python3 -m plypper compile -o menutest.ply referenz/dos/fall169/CHECK.PRG
PLYPPER_LIBRARY_PROFILE=dio4cl52 python3 -m plypper run menutest.ply
```

Für den vollen Funktionsumfang liest der Compiler 14 lokale PRC-Module aus dem Verzeichnis `WCL31/DIOLIB/PRG` und bindet die benötigten Module in die Anwendung ein. Die vier C-Funktionen aus DIORTNS stellt Plypper selbst bereit. Die fertige Datei enthält das gewählte Profil und läuft auf einer anderen Plypper-Installation ohne DIO-Originaldateien. Für die Browse-Tastenkürzel liefert die Anwendung `SVFunc()` und `SVAlias()`.

```sh
python3 -m plypper compile --dio52-sources "$DIO4CL52_SOURCES" \
    -I "$DIO4CL53_ROOT/INCLUDE" -o anwendung.ply MAIN.PRG
python3 -m plypper run anwendung.ply
```

## Fenster im DOS-Vergleich

Die Referenzläufe linken die originale `DIO4CL52.LIB` mit der im Projekt eingerichteten **CA-Clipper-5.3-Laufzeit und Blinker** und führen die EXE unter DOSBox-X aus. Die folgenden Beobachtungen gelten für diese Kombination. Ein Lauf mit einer separaten Clipper-5.2-Laufzeit steht aus.

| Beobachtung | Verhalten im 5.2-Profil |
| --- | --- |
| Gesicherter Bereich | `OpenWin()` sichert nur das Fensterrechteck. Ein Fenster mit 8 Zeilen und 24 Spalten belegt 384 Bytes. Dasselbe Fenster belegt im 5.3-Test mit Schatten 468 Bytes. |
| Rahmen und Titel | Einfache und doppelte Rahmen verwenden die gewählte Rahmenfarbe. Der Titel verwendet `WinTitleColor()`. Ein rahmenloses Fenster ohne Titel lässt den Cursor an seiner vorherigen Position. |
| Cursor nach dem Schließen | Der fünfte Eintrag von `W_S<name>` enthält beim Öffnen die Druckzeile `PRow()`, der sechste die Bildschirmspalte `Col()`. `CloseWin()` stellt die Werte aus diesen beiden Einträgen wieder her. Der Vergleich variiert Druck- und Bildschirmposition unabhängig. |
| Verschachtelung und Grenzen | Die Fälle prüfen benannte und aktuelle Fenster, explizite Auswahl, Korrektur von Referenzargumenten am Rand, Schließen vor dem ersten Öffnen und den Fehler beim 26. Fenster. |

[Neun vollständige DOS-Fensterbilder](../../referenz/dos/fall168/README.de.md) · [Cursorprobe](../../referenz/dos/fall169/README.de.md)

## Die fünf zusätzlichen Exporte

| Aufruf | Verhalten |
| --- | --- |
| `SubLevel(n,top,left,height,width[,save])` | Legt die Menüeinträge in `M_M<pfad>` und sechs Einstellungen in `M_P<pfad>` an. Hängt `@` an `M_ITEM` an. Ein übergebenes `.F.` setzt wie jeder von NIL verschiedene Wert das Sicherungsflag. |
| `MenuItem(action,label,message[,column])` | Erhöht das letzte Zeichen des Menüpfads und schreibt Aktion, Beschriftung, Hilfetext und gegebenenfalls Spalte. Bei einem überzähligen Eintrag ist der Pfad bereits erhöht, wenn `BASE/1133` gemeldet wird. |
| `PopLevel()` | Entfernt die letzte Pfadstelle. Bei bereits leerem Pfad bleibt dieser leer und der Aufruf liefert NIL. |
| `CursorStat()` | Liefert für den ausgeblendeten Cursor `.F.` und für die vier getesteten sichtbaren Cursorformen `.T.`. |
| `CheckID(cRecord)` | Liest Bytes 10 bis 75 der DOS-Zeichenkette. Das hohe Byte ist das XOR aller 66 Bytes, das niedrige das XOR jedes zweiten Bytes ab Byte 10. Das Ergebnis ist eine vorzeichenbehaftete 16-Bit-Zahl. Das C-Original prüft die Eingabelänge nicht. Plypper meldet bei weniger als 75 Bytes einen Fehler. |

`MenuInit()` initialisiert den leeren Menüpfad und die beiden Statusvariablen. Fall 169 protokolliert auch die beobachteten Rückgaben der Menüprozeduren mit und ohne Spaltenargument. [DOS-Protokoll](../../referenz/dos/fall169/erwartet/RESULT.TXT)

## Vergleiche wiederholen

Die Fälle 168, 169 und 171 laufen direkt gegen die gespeicherten DOS-Ergebnisse. Für 170, 172 und 173 wird lokal aus den Originalquellen gebaut. Für einen frischen DOS-Lauf benötigt der Runner die Standardinstallation des Projekts und die folgenden Pfade.

| Variable | Inhalt |
| --- | --- |
| `DIO4CL52_LIB` | Pfad zur originalen Datei `WCL31/DIO4CL52.LIB` |
| `DIO4CL52_SOURCES` | Verzeichnis `WCL31/DIOLIB/PRG` |
| `DIO4CL53_ROOT` | Gemeinsame Referenzinstallation mit `INCLUDE/` und den Hilfsbibliotheken REICOM, CT und LLIBCE in `LIB/` |
| `WCL31_SOURCE` | Verzeichnis `WCL31/AGENCY/SOURCE` mit `WCL78.PRG` für Fall 172 |
| `DOSBOX_X` | DOSBox-X-Programm für die Option `--dos` |

```sh
python3 referenz/programm.py fall168 fall169 fall171
python3 referenz/programm.py fall170 fall172 fall173
python3 referenz/programm.py --dos fall168 fall169 fall170 fall171 fall172 fall173
```

Fall 170 prüft die Linkersymbole und einen Ablauf mit Rechner, indizierter DBF, Menü und GET. Fall 171 vergleicht Datumsumrechnung, Versionsmeldung und Farbdateien. Fall 172 öffnet die Verzeichniseinstellungen mit dem unveränderten WCL-Modul und bricht mit Escape ab. Fall 173 prüft Position und Farbattribute der Einfügeanzeige während des aktiven GET. [Integration](../../referenz/dos/fall170/README.de.md) · [Datum und Farben](../../referenz/dos/fall171/README.de.md) · [WCL-Dialog](../../referenz/dos/fall172/README.de.md) · [Einfügeanzeige](../../referenz/dos/fall173/README.de.md)
