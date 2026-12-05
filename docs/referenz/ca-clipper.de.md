# Originale CA-Clipper-5.3-Bibliotheken

[English](ca-clipper.md) · [DOS-Vergleichssuite](../../referenz/dos/README.de.md)

Die folgenden Vergleichsfälle verwenden die mit CA-Clipper 5.3 ausgelieferten Bibliotheken. Das [OMF-Verzeichnis für EXTEND.LIB](../../referenz/dos/fall219/erwartet/EXPORTS.TXT) erfasst die 190 öffentlichen Symbole des geprüften Originals. Dazu gehören interne Einstiege von TBrowse, Report und Label.

| Bibliothek | Neu geprüfter Umfang | Vergleich |
| --- | --- | --- |
| `EXTEND.LIB` | `AMPM()`, `DAYS()`, `ELAPTIME()`, `SECS()`, `TSTRING()`, `LENNUM()`, `MOD()`, `FKLABEL()`, `FKMAX()`, `GETE()`, `RAT()`, `PAD()`, `PADC()`, `PADL()`, `PADR()`, `ISLOWER()`, `ISUPPER()`, `SOUNDEX()`, `HARDCR()`, `MEMOTRAN()`, `MEMOLINE()` und `READKEY()` | [Fall 219](../../referenz/dos/fall219/README.de.md) |
| `CLIPPER.LIB` | `ATAIL()`, `DBTABLEEXT()`, `HEADER()`, `RECSIZE()`, `LUPDATE()`, `DBRLOCKLIST()` und `DBRUNLOCK()` | [Fall 220](../../referenz/dos/fall220/README.de.md) |
| `EXTEND.LIB` und `CLIPPER.LIB` | `ADIR()`, `DEFPATH()`, `MAKEDIR()` und DOS-Pfade in `FCREATE()` und `FOPEN()` | [Fall 221](../../referenz/dos/fall221/README.de.md) |
| `EXTEND.LIB` und `CLIPPER.LIB` | `MLPos()`, `MLCToPos()` und `MPosToLC()` | [Fall 222](../../referenz/dos/fall222/README.de.md) |
| `EXTEND.LIB` | `CurDir()`, `DirChange()`, `DirRemove()`, `DiskChange()`, `DiskName()`, `DiskSpace()`, `IsDisk()`, `MakeDir()` | [Fall 223](../../referenz/dos/fall223/README.de.md) |
| `EXTEND.LIB` | Alle 14 `_COLOR`-Exporte für Farbpaare und Standardpaletten | [Fall 224](../../referenz/dos/fall224/README.de.md) |
| `CLIPPER.LIB` | `DbInfo()`, `DbFieldInfo()`, `DbRecordInfo()` und `FCount()` | [Fall 225](../../referenz/dos/fall225/README.de.md) |
| `CLIPPER.LIB` | `DbRelation()` und `DbRSelect()` | [Fall 226](../../referenz/dos/fall226/README.de.md) |
| `CLIPPER.LIB` | `DbOrderInfo()` für NTX und CDX | [Fall 227](../../referenz/dos/fall227/README.de.md) |
| `CLIPPER.LIB` | `RddList()` und `RddRegister()` | [Fälle 228–233](../../referenz/dos/fall228/README.de.md) |
| `CLIPPER.LIB` | Erweiterte `DbOrderInfo()`-Operationen für NTX und CDX, Rückgaben bei NDX und MDX | [Fall 234](../../referenz/dos/fall234/README.de.md) · [Fall 235](../../referenz/dos/fall235/README.de.md) · [Fall 236](../../referenz/dos/fall236/README.de.md) · [Fall 237](../../referenz/dos/fall237/README.de.md) |
| `CLIPPER.LIB` | Ordnungslisten, Schlüsselnavigation, Indexaufbau, Scoped Relations und Treiberwahl | [Fall 238](../../referenz/dos/fall238/README.de.md) · [Fall 239](../../referenz/dos/fall239/README.de.md) · [Fall 240](../../referenz/dos/fall240/README.de.md) · [Fall 241](../../referenz/dos/fall241/README.de.md) · [Fall 242](../../referenz/dos/fall242/README.de.md) |
| `CLIPPER.LIB` | Feld- und Speichervariablenblöcke aus `VBLOCK` | [Fall 243](../../referenz/dos/fall243/README.de.md) · [Fall 244](../../referenz/dos/fall244/README.de.md) |
| `CLIPPER.LIB` | Anzeige-Puffer und Palettenfunktionen aus `GT` und `COLOR` | [Fall 245](../../referenz/dos/fall245/README.de.md) |
| `CLIPPER.LIB` | Standardausgabe, Bildschirm- und Druckerausgabe sowie `Alert()` | [Fall 246](../../referenz/dos/fall246/README.de.md) · [Fall 247](../../referenz/dos/fall247/README.de.md) · [Fall 248](../../referenz/dos/fall248/README.de.md) |
| `CLIPPER.LIB` | Direkte Bildschirmausgabe, Monitorzustand und Abfrage vorgemerkter Tasten | [Fall 249](../../referenz/dos/fall249/README.de.md) · [Fall 250](../../referenz/dos/fall250/README.de.md) · [Fall 251](../../referenz/dos/fall251/README.de.md) |

`DBRLOCKLIST()` gibt die einzeln gesperrten Datensätze in der Reihenfolge ihrer Sperrung zurück. `DBRUNLOCK(n)` gibt den einzelnen Datensatz frei. `LUPDATE()` liest das DBF-Kopfdatum wie CA-Clipper 5.3 mit der Jahresbasis 1900. `ADIR()` meldet die Zahl der gefundenen Einträge und füllt nur bereits vorhandene Plätze in den übergebenen Arrays. `MAKEDIR()` gibt positive DOS-Fehlercodes zurück.

```sh
python3 referenz/programm.py fall219 fall220 fall221 fall222 fall223 fall224 fall225 fall226 fall227 fall228 fall229 fall230 fall231 fall232 fall233 fall234 fall235 fall236 fall237 fall238 fall239 fall240 fall241 fall242 fall243 fall244 fall245 fall246 fall247 fall248 fall249 fall250 fall251
python3 referenz/programm.py --dos fall219 fall220 fall221 fall222 fall223 fall224 fall225 fall226 fall227 fall228 fall229 fall230 fall231 fall232 fall233 fall234 fall235 fall236 fall237 fall238 fall239 fall240 fall241 fall242 fall243 fall244 fall245 fall246 fall247 fall248 fall249 fall250 fall251
```

`RddList([nTyp])` liefert die sichtbaren Treiber in Registrierungsreihenfolge. `RDDSYS.CH` stellt die Konstanten `RDT_FULL`, `RDT_TRANSFER` und `RDT_HIDDEN` bereit. Ohne eigene Startdefinition beginnt das Programm mit `DBF` und `DBFNTX`. `REQUEST` und Texttransfers können weitere Treiber bereits beim Start einbinden. [Startreihenfolge und Filter](../../referenz/dos/fall228/README.de.md) · [Texttransfer](../../referenz/dos/fall231/README.de.md)

`RddRegister(cName [, nTyp])` registriert einen verfügbaren Treiber und liefert `NIL`. Plypper stellt die eingebauten Treiber als Implementierungen bereit. Unter DOS muss der jeweilige Treiber gelinkt sein. Doppelte und nicht verfügbare Treiber sowie Namen mit mehr als acht Zeichen führen zum Programmabbruch. [Explizite Registrierung](../../referenz/dos/fall229/README.de.md) · [Fehlerfälle](../../referenz/dos/fall230/README.de.md)

`DbOrderInfo()` verwendet die Konstanten aus `ORD.CH`. Die erweiterten Operationen berücksichtigen den jeweiligen Treiber. Bei CDX unterscheiden sich gefilterte und ungefilterte Schlüsselanzahlen und -positionen. Beide berücksichtigen den Scope. Die NTX-Indexhandles sind in Plypper für Lese- und Suchzugriffe verfügbar. [CA-Clipper-5.3-Referenz](https://harbour.github.io/ng/c53g01c/ng2a6f6.html)

Der Abgleich der lokalen `CLIPPER.LIB` ordnet alle 75 öffentlichen PRG-Symbole der neun geprüften RDD- und Order-Module Plypper-Funktionen zu. Native C-Treibertabellen und interne `__DB…`-Hilfssymbole haben einen eigenen ABI- und Dateiformatkontext. [CA-Clipper-Funktionsreferenz](https://harbour.github.io/ng/c53g01c/ng797cd.html)
