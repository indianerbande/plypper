# BASECLS.LIB

[English](basecls.md) · [SuperClass](superclass.de.md)

Das archivierte `BASECLS.LIB` exportiert 709 öffentliche Symbole. Mit `SUPERCLS.LIB` teilt es 619 davon. Sechs gemeinsame Module sind bytegleich. Das Modul `MAKER` liefert in BASECLS den internen Einstieg `BASECLASSD`, während der SuperClass-Header für Anwendungsklassen `NEWCLASSDE` verwendet. [Exportinventar](../../referenz/dos/fall188/erwartet/EXPORTS.TXT) · [90 zusätzliche Exporte](../../referenz/dos/fall188/erwartet/ADDED.TXT)

## Verwendung in ClipCom 4

Der archivierte Linkplan nennt beide Bibliotheken. Das archivierte `CC4.OBJ` referenziert `NEWCLASSDE` und weitere SuperClass-Funktionen. Seine OMF-Referenzen enthalten keinen zusätzlichen BASECLS-Export. Ein neuer DOS-Link mit Blinker löst mit und ohne BASECLS dieselben öffentlichen Symbole auf, einschließlich `NEWCLASSDE` aus `MAKER`. Für diesen Link genügen die lokal verfügbaren Clipper-, CT-, TPC-, LLIBCE- und SuperClass-Bibliotheken sowie `CTGR.OBJ`. [Referenzen aus CC4.OBJ](../../referenz/dos/fall188/erwartet/CLIPCOM.TXT)

## Implementierte Einstiegspunkte

Wähle beim Ausführen `PLYPPER_LIBRARY_PROFILE=basecls`. Die Objekte verwenden den SuperClass-Kern. Eigene SuperClass-Klassen können von ihnen erben. Der Test in Fall 190 erbt von `Pt()` und ruft mit `SuperBlock()` eine Methode der Basisklasse auf.

| Einstiegspunkte | Verhalten und Vergleich |
| --- | --- |
| `Pt()`, `ListItem()` | Initialisierung, geschützte Koordinaten, Bewegungen, Vererbung und Klonen sowie Wert und Nachbarverweise eines Listeneintrags. [Fall 188](../../referenz/dos/fall188/README.de.md) |
| `SList()`, `DList()`, `Stack()`, `Queue()` | Navigation, Einfügen, Löschen, LIFO und FIFO, Startwerte und leere Container. `DList:Skip()` liefert die tatsächlich zurückgelegte Schrittzahl. [Fall 189](../../referenz/dos/fall189/README.de.md) |
| `Dictionary()` | Speichert Schlüssel-Wert-Paare in standardmäßig 31 Hash-Buckets. `Eval(bBlock)` übergibt je Aufruf ein Paar als Array. [Fall 189](../../referenz/dos/fall189/README.de.md) |
| `Color()`, `ColorNew()`, `AsArray()` | Paletten lesen, gezielt ändern und aktivieren. `AsArray()` trennt an Kommas und erhält leere Elemente. [Fall 191](../../referenz/dos/fall191/README.de.md) |
| `SystemSett()`, `SetNew()` | Sichert mit `GetSetup()` und stellt mit `RestoreSetup()` 35 SET-Optionen wieder her. `SetNew()` legt direkt einen Schnappschuss an. [Fall 192](../../referenz/dos/fall192/README.de.md) |
| `Image()` | Sichert ein Bildschirmrechteck und stellt es an der gewählten Position wieder her. Bewegungsgrenzen, Zentrierung und drei vollständige Textbildschirme sind verglichen. [Fall 193](../../referenz/dos/fall193/README.de.md) |
| `Page()`, `P_AtSay()`, `P_Box()`, `P_GetWind()` | Textseiten, Rahmen, Ausschnitte und Druckdateien. Die drei Pufferroutinen schreiben in ein per Referenz übergebenes Argument. [Fall 194](../../referenz/dos/fall194/README.de.md) |

Die vollständige Archivkompatibilität bleibt offen. Dazu gehören die Menüklassen, die Mausbibliothek, die DBF-Objektklassen sowie interne Einstiege wie `BASECLASSD`. Das Exportinventar enthält die Namen für den weiteren Abgleich.

## Vergleiche wiederholen

```sh
python3 referenz/programm.py fall188 fall189 fall190 fall191 fall192 fall193 fall194
python3 referenz/programm.py --dos fall188 fall189 fall190 fall191 fall192 fall193 fall194
python3 referenz/basecls.py --dos
```

Der erste Befehl verwendet die gespeicherten DOS-Ergebnisse. Für die frischen DOS-Läufe verweist `BASECLS_ROOT` auf die lokale Installation mit `LIB/BASECLS.LIB`, `LIB/SUPERCLS.LIB` und den Hilfsbibliotheken. Der ClipCom-Link verwendet zusätzlich `OBJ/CTGR.OBJ` und `CLIPCOM4_ROOT` mit dem archivierten `CC4.OBJ`. Die Referenzläufe verwenden CA-Clipper 5.3, Blinker und DOSBox-X. [DOS-Einrichtung](../../referenz/dos/README.de.md)
