# DIOLIB52.LIB aus WCL 3.0

[English](diolib52.md) · [DIO4CL52.LIB aus WCL 3.1](dio4cl52.de.md) · [DIOCLIP5 für Fax/Telex](dioclip5.de.md)

Das Profil `diolib52` unterstützt alle 140 Clipper-Einstiegspunkte der Bibliothek, die der originale Linkplan von WCL 3.0 mit `LIB diolib52` lädt. 61 davon stehen direkt in der Runtime zur Verfügung. Für die übrigen bindet der Compiler die benötigten Module aus den lokalen WCL-3.0-Quellen ein.

## Exportabgleich mit WCL 3.1

| | WCL 3.0 · DIOLIB52 | WCL 3.1 · DIO4CL52 |
| --- | ---: | ---: |
| OMF-Module | 15 | 17 |
| Öffentliche Symbole | 143 | 161 |
| Davon Clipper-Einstiegspunkte | 140 | 158 |
| Interne C-Symbole in DIODATES | 3 | 3 |
| Rechnerfunktion | `ZeroRTrim()` | `ZeroTrim()` |

142 öffentliche Symbole stimmen in Modul und Namen überein. WCL 3.1 ergänzt zwei Einträge aus DIODIR und 16 aus DIOGETS. In WCL 3.0 liefert das Anwendungsmodul `WCL78.PRG` die Funktionen `ValidDir()` und `ErrHand2()`. Für `READ` nutzt es das GET-System der Clipper-Laufzeit. `ZeroRTrim(@text)` entfernt rechts stehende Nullen und ändert auch die übergebene Variable. Aus `"100.00"` wird `"100."`. SHA-256 des geprüften Archivs ist `d96294a0190506294d3048e5199162089f3483618dc187c3a6cb48dd907b9837`. [WCL-3.0-Inventar](../../referenz/dos/fall174/erwartet/EXPORTS.TXT) · [WCL-3.1-Inventar](../../referenz/dos/fall168/erwartet/EXPORTS.TXT)

## Fenster im DOS-Vergleich

`OpenWin()` sichert genau das Fensterrechteck. Für acht Zeilen und 24 Spalten sind es 384 Bytes. Bei unterschiedlicher Druck- und Bildschirmposition enthält der fünfte Eintrag in `W_S<name>` die Druckzeile `PRow()`, der sechste die Bildschirmspalte `Col()`. `CloseWin()` verwendet beim Wiederherstellen die aktuellen Werte beider Einträge. Neun vollständige Bildschirmaufnahmen und die Zustandsprotokolle stimmen in den geprüften Abläufen auch mit WCL 3.1 überein. Dazu gehören verschachtelte Fenster, Schließen mit und ohne Namen, Randkorrektur, Cursorform und der Fehler beim 26. Fenster. Der DOS-Vergleich verwendet das WCL-3.0-Originalarchiv mit CA-Clipper 5.3 und Blinker unter DOSBox-X. Eine separate Clipper-5.2-Laufzeit wurde hier nicht vermessen. [Fenstertest](../../referenz/dos/fall174/README.de.md) · [Cursorprobe](../../referenz/dos/fall175/README.de.md)

## Bauen und prüfen

Für ein Programm mit den nativen Funktionen genügt das Laufzeitprofil. Beispiel mit dem Fensterprüfprogramm aus Fall 174:

```sh
python3 -m plypper compile -o fenster.ply referenz/dos/fall164/CHECK.PRG
PLYPPER_LIBRARY_PROFILE=diolib52 python3 -m plypper run fenster.ply
```

Für die vollständige Schnittstelle erwartet `--diolib52-sources` die zwölf benötigten PRG-Module aus `WCL30/DIOLIBNG.ORG`. Der Compiler liest die Clipper-Header einschließlich `INKEY.CH`, bindet die benötigten Module ein und speichert das Profil im Bytecode. Programme, die den Browse-Code verwenden, liefern die Rückruffunktionen `SVFunc()` und `SVAlias()`. Zum Ausführen der fertigen Datei genügt Plypper.

```sh
python3 -m plypper compile --diolib52-sources "$DIOLIB52_SOURCES" \
    -I "$DIO4CL53_ROOT/INCLUDE" -o anwendung.ply MAIN.PRG
python3 -m plypper run anwendung.ply
```

| Variable für die Referenztests | Lokaler Pfad |
| --- | --- |
| `DIOLIB52_LIB` | `WCL30/DIOLIBNG.ORG/DIOLIB52.LIB` |
| `DIOLIB52_SOURCES` | `WCL30/DIOLIBNG.ORG` |
| `WCL30_SOURCE` | `WCL30/WCLPACK.ORG` mit dem originalen `WCL78.PRG` |
| `DIO4CL53_ROOT` | Gemeinsame Installation mit `INCLUDE/` und den Hilfsbibliotheken REICOM, CT und LLIBCE in `LIB/` |
| `DOSBOX_X` | DOSBox-X für den frischen Vergleich |

```sh
python3 referenz/programm.py fall174 fall175 fall178
python3 referenz/programm.py fall176 fall177
python3 referenz/programm.py --dos fall174 fall175 fall176 fall177 fall178
```

Die erste Zeile läuft gegen die gespeicherten DOS-Ergebnisse ohne Originalinstallation. Fall 176 prüft den vollständigen Link, Rechner, Menüs und DBF-Zugriffe. Beim frischen Lauf vergleicht er auch die Exporte mit der Blinker-Map. Fall 177 öffnet den WCL-3.0-Verzeichnisdialog, beendet ihn mit Escape und vergleicht drei Bildschirme. Fall 178 zeichnet die Einfügeanzeige während und nach der Eingabe auf. [Quellenlink und Rechner](../../referenz/dos/fall176/README.de.md) · [WCL-Dialog](../../referenz/dos/fall177/README.de.md) · [GET-Anzeige](../../referenz/dos/fall178/README.de.md)
