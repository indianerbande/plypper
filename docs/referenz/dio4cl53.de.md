# DIO4CL53.LIB

[English](dio4cl53.md) · [DIO4CL52 / WCL 3.1](dio4cl52.de.md)

Die DOS-Bibliothek enthält 156 öffentliche Symbole in 17 Objektmodulen. 153 davon sind aus Clipper aufrufbar. Die übrigen drei sind C-Hilfssymbole in DIODATES. Das Inventar enthält Modul und exakte Schreibweise beim Linken, einschließlich der auf zehn Zeichen gekürzten Namen wie `WINTEXTCOL`. Fall 166 prüft außerdem die 144 Symbole der Clipper-Module und die zwölf residenten Symbole des C-Moduls in der Blinker-Map des Originals. [Exportinventar](../../referenz/dos/fall164/erwartet/EXPORTS.TXT)

## DIO-Programm bauen

53 unterschiedliche DIO-Einstiegspunkte stellt Plypper direkt bereit. Dazu gehören die benannten Fenster, Monitor- und Farbfunktionen, Datums- und Dauerumrechnungen sowie einzelne Zeichenketten- und Versionsfunktionen. Für diese Funktionen genügt es, das Programm normal zu kompilieren und beim Start das DIO-Profil zu wählen. Im Projektverzeichnis zeigt Fall 164 einen vollständigen Aufruf.

```sh
python3 -m plypper compile -o windows.ply referenz/dos/fall164/CHECK.PRG
PLYPPER_LIBRARY_PROFILE=dio4cl53 python3 -m plypper run windows.ply
```

DIOWIND, DIODATES und DIODAT2 sind vollständig nativ verfügbar. Bei DIOCOLOR benötigt nur der interaktive Farbeditor `DIOColor()` die Originalquellen. Hinzu kommen die nativen Funktionen `ZeroTrim()`, `AddSpace()`, `DIOComp()`, `GetVers()` und `LeadZero()`.

Für alle 153 Einstiegspunkte benötigt der Compiler lokal die ursprünglichen Clipper-Quellen und Header. Er liest 15 PRC-Module und bindet die durch Aufrufe und `EXTERNAL` benötigten Module in die Anwendung ein. Fenstermodul und Datumserweiterung stellt Plypper bereit. Eigene Anwendungsfunktionen haben Vorrang. Namen, die ausschließlich in Makros vorkommen, lassen sich mit `EXTERNAL` zum Linken anfordern. Die fertige Bytecode-Datei enthält das DIO-Profil und läuft auf einer anderen Plypper-Installation ohne PRCs, Header oder DOS-Bibliothek.

```sh
python3 -m plypper compile --dio-sources "$DIO4CL53_SOURCES" \
    -I "$DIO4CL53_ROOT/INCLUDE" -o anwendung.ply MAIN.PRG
python3 -m plypper run anwendung.ply
```

Die Anwendung liefert `SwitchColor()` für beschriftete Rahmen sowie `SVFunc()` und `SVAlias()` für die Tastenkürzel im Browse. Die isolierten DOS-Tests linken DIO vor REICOM, CLIPPER und CT. Bei überlappenden Symbolen wie `BACKGROUND` bestimmt die Reihenfolge, welche Implementierung zum Zug kommt. Der WCL-Test verwendet die Linkreihenfolge der Anwendung.

## OpenWin und CloseWin

```clipper
OpenWin(cName, nTop, nLeft, nHeight, nWidth, cType, cTitle, cBorder, cText)
SlctWin(cName)
CloseWin(cName)
```

Die letzten vier Argumente von `OpenWin()` sind optional. Der Standardrahmen ist einfach (`"S"`). `"D"` zeichnet einen Doppelrahmen, `"N"` öffnet ein rahmenloses Fenster. Zeile und Spalte zählen ab null. DIO passt den Rahmen in den Bereich bis Zeile 22 und Spalte 79 ein. Der Schatten reicht eine Zeile tiefer und zwei Spalten weiter nach rechts, höchstens bis zum Bildschirmrand. DIO aktualisiert die öffentlichen Variablen `W_NR`, `W_WINDOW`, `RDISP` und `CDISP`. Bei Referenzübergabe erhält der Aufrufer die angepasste Position sowie Höhe und Breite als Abstand zur letzten belegten Zeile bzw. Spalte.

`CloseWin()` schließt standardmäßig das aktuelle Fenster und stellt Bildschirmausschnitt, Cursorposition, Cursorform und Farben wieder her. Alle drei Fensterfunktionen liefern bei Erfolg die Zahl null. Vor dem ersten Öffnen löst `CloseWin()` den Fehler `BASE/1003` für `W_NR` aus. Beim 26. Fenster erhöht DIO zuerst den Fensterzähler und meldet anschließend `BASE/1133`. [Fenstertest mit Bildschirmaufnahmen](../../referenz/dos/fall164/README.de.md)

## DOS-Vergleiche wiederholen

Die Fälle 164 und 165 laufen in einem frischen Checkout gegen die gespeicherten DOS-Ergebnisse. Fall 166 und 167 benötigen die lokalen DIO-Quellen, Fall 167 zusätzlich das unveränderte WCL-Anwendungsmodul. Die Umgebungsvariablen verweisen auf die eigene Installation.

| Variable | Inhalt |
| --- | --- |
| `DIO4CL53_ROOT` | Installation mit `INCLUDE/` und den DOS-Bibliotheken `LIB/{DIO4CL53,REICOM,CT,LLIBCE}.LIB` |
| `DIO4CL53_SOURCES` | Verzeichnis mit `DIORTNS.PRC` und den weiteren Original-PRCs |
| `WCL32_SOURCE` | Verzeichnis mit `WCL78.PRG` |
| `DOSBOX_X` | DOSBox-X-Programm für den neuen Lauf mit der lokalen Clipper- und Blinker-Installation |

```sh
python3 referenz/programm.py fall164 fall165
python3 referenz/programm.py fall166 fall167
python3 referenz/programm.py --dos fall164 fall165 fall166 fall167
```

Die Tests vergleichen neun vollständige Fensterbilder, Datumsgrenzen und Farbdateien, DBF-Daten auf dem Weg über Speichervariablen, Menüauswahl, eine Rechnereingabe, eine indizierte DIOEdit-Tabelle mit Browse-Callback, Druckereinstellungen, GET-Eingabe und drei vollständige WCL-Bildschirme. Die Symbolprüfungen decken den Linkumfang ab. Die interaktiven Vergleiche belegen die genannten Abläufe. Konkurrierende Netzwerkzugriffe und physische Druckausgabe liegen außerhalb dieser Fälle. [Datum und Farben](../../referenz/dos/fall165/README.de.md) · [DIO-Integration](../../referenz/dos/fall166/README.de.md) · [WCL-Dialog](../../referenz/dos/fall167/README.de.md)
