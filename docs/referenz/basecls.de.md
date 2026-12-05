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
| `ColorSpec()`, `MenuBase()`, `BarMenu()`, `BoxMenu()`, `Prompt()`, `MenuLine()` | Menüleiste, Menübox, Farben, Trennlinien und Bildschirmwiederherstellung. Dazu gehören die `...New`-Fabriken sowie `Upper2Alt()`. [Fall 195](../../referenz/dos/fall195/README.de.md) · [Fall 204](../../referenz/dos/fall204/README.de.md) · [Fall 206](../../referenz/dos/fall206/README.de.md) |
| `MenuTo()`, `PopMenu()`, `MenuPrompt()` | Tastaturauswahl, Verfügbarkeit, Verlassen mit Escape und Auswahlposition. `GetBlock(n)` liefert den Aktionsblock zur anschließenden Ausführung. [Fall 196](../../referenz/dos/fall196/README.de.md) · [Fall 205](../../referenz/dos/fall205/README.de.md) |
| `Mou*()`, `Mou_*()`, `ChyDale_Mo()` | Treiberstart, Sichtbarkeit, Mausposition, Referenzparameter und Ereignisstatus. Das Plypper-Textfenster liefert Zeigerereignisse an den Treiber. [Fälle 197](../../referenz/dos/fall197/README.de.md), [198](../../referenz/dos/fall198/README.de.md) und [201](../../referenz/dos/fall201/README.de.md) · [Fall 207](../../referenz/dos/fall207/README.de.md) |
| `Dbf()`, `DbfScope()`, `Fld()`, `FldVirt()`, `FldDict()`, `Index()`, `ORelation()` | Arbeitsbereiche, Feldobjekte, virtuelle Ausdrücke, NTX-Indizes, Wertebereiche, Sperren und Relationen. [Fälle 199](../../referenz/dos/fall199/README.de.md), [200](../../referenz/dos/fall200/README.de.md) und [203](../../referenz/dos/fall203/README.de.md) · [Fall 208](../../referenz/dos/fall208/README.de.md) |
| `BaseClassD()` | Der interne Klassenerzeuger meldet bei Anwendungsklassen oder fehlendem Klassenschlüssel den Fehler des Originals. Anwendungsklassen verwenden `NewClassDef()`. [Fall 202](../../referenz/dos/fall202/README.de.md) |

Das Profil kennt alle 90 zusätzlichen Exportnamen. Die Vergleichsfälle prüfen die beschriebenen Abläufe. Verschachtelte Menüboxen mit Rückkehr per Escape, Kurzwahl und Bildschirmwiederherstellung sind in Fall 206 verglichen. Fall 207 prüft Mausklicks über den emulierten DOS-Treiber. Fall 208 prüft DBF-Sperren, gleichzeitige Änderungen und die Sichtbarkeit festgeschriebener Daten in zwei Sitzungen.

Das archivierte `Dbf():Init()` versucht beim Öffnen bereits, die Indexliste zu durchlaufen. Die Vergleichsfälle setzen deshalb für ein frisch erzeugtes Objekt `aIndex := {}`, wenn die Tabelle erfolgreich geöffnet werden soll. Sie prüfen auch die Originalfehler beim Schließen, beim Aufruf von `LockRecord()` und bei fehlerhaften Relationsobjekten.

## Vergleiche wiederholen

```sh
python3 referenz/programm.py fall188 fall189 fall190 fall191 fall192 fall193 fall194 fall195 fall196 fall197 fall198 fall199 fall200 fall201 fall202 fall203 fall204 fall205 fall206
python3 referenz/programm.py --dos fall188 fall189 fall190 fall191 fall192 fall193 fall194 fall195 fall196 fall197 fall198 fall199 fall200 fall201 fall202 fall203 fall204 fall205 fall206
python3 referenz/basecls.py --dos
python3 referenz/basecls_runtime.py
python3 referenz/basecls_runtime.py --dos
```

Der erste Befehl verwendet die gespeicherten DOS-Ergebnisse. Für die frischen DOS-Läufe verweist `BASECLS_ROOT` auf die lokale Installation mit `LIB/BASECLS.LIB`, `LIB/SUPERCLS.LIB` und den Hilfsbibliotheken. Der ClipCom-Link verwendet zusätzlich `OBJ/CTGR.OBJ` und `CLIPCOM4_ROOT` mit dem archivierten `CC4.OBJ`. Die Referenzläufe verwenden CA-Clipper 5.3, Blinker und DOSBox-X. [DOS-Einrichtung](../../referenz/dos/README.de.md)
