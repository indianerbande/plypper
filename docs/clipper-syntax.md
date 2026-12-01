# Clipper-Syntax und Kompatibilität

Plypper übersetzt PRG-Quellen für CA-Clipper 5.3 und unterstützt ausgewählte Funktionen von Clipper Tools 3, Class(y) 2.4b und SuperClass. Die folgenden Profile beschreiben den Umfang, den die verlinkten Referenzfälle prüfen. Für weitere Varianten gibt es die Handbücher zu [CA-Clipper 5.3](https://harbour.github.io/doc/clc53.html) und [Clipper Tools 3](https://harbour.github.io/doc/clct3.html).

## Schnellübersicht zur Syntax

| Bereich | Unterstützte Schreibweisen |
| --- | --- |
| Routinen und Sichtbarkeit | `PROCEDURE Name(...)`, `FUNCTION Name(...)`, `INIT PROCEDURE`, `EXIT PROCEDURE`, `RETURN [Wert]`, `LOCAL`, `STATIC`, `PRIVATE`, `PUBLIC`, `MEMVAR`, `ANNOUNCE`, `REQUEST`, `EXTERNAL` |
| Kontrollfluss | `IF ... ELSEIF ... ELSE ... ENDIF`, `DO CASE ... ENDCASE`, `FOR ... NEXT`, `DO WHILE ... ENDDO`, `BEGIN SEQUENCE ... RECOVER USING ... END SEQUENCE` |
| Ausdrücke | `:=`, einsbasierte Arrayindizes, `{\|x\| Ausdruck}` als Codeblock, `@Variable` als Referenzargument, Laufzeitmakros mit `&` |
| Datenbank | `USE`, `SELECT`, `APPEND BLANK`, `APPEND FROM`, `REPLACE ... WITH`, `INDEX ON ... TO`, `SEEK`, `SET FILTER TO`, `COPY STRUCTURE`, `COPY TO`, `SORT`, `TOTAL`, `JOIN`, `UPDATE` |
| Textoberfläche | `? / ??`, `@ ... SAY`, `@ ... GET`, `READ`, `@ ... BOX`, `@ ... TO`, `@ ... PROMPT`, `MENU TO`, `SAVE SCREEN`, `RESTORE SCREEN` |
| Ausgabe und Dateiaustausch | `LIST`, `DISPLAY`, `TEXT ... ENDTEXT`, `TYPE`, `SAVE ... ALL LIKE/EXCEPT`, `RESTORE ... ADDITIVE`, `REPORT FORM`, `LABEL FORM` |

Das [Einstiegsprojekt](../beispiele/einstieg/main.prg) zeigt einen Funktionsaufruf über zwei PRG-Module. Die [Syntaxregeln im Standardheader](../plypper/include/STD.CH) zeigen die unterstützten Befehlsvarianten und ihre optionalen Klauseln. Weitere Beispiele gibt es für [Kontrollfluss und Fehlerbehandlung](../referenz/dos/fall36/CHECK.PRG), [Codeblöcke](../referenz/dos/fall46), [Datenbankbefehle](../referenz/dos/fall95) und [Formulare](../referenz/dos/fall93).

## Bekannte Grenzen

| Bereich | Offen oder abweichend |
| --- | --- |
| CA-Clipper 5.3 | `APPEND FROM` und `COPY TO` unterstützen DBF, `SDF` und `DELIMITED` in den geprüften Varianten. Für die Datensatzauswahl beim Indexaufbau, die Grafik- und Objektklauseln der GET-Steuerelemente, `DBRLOCKLIST()` sowie die Direktiven `#error` und `#stdout` bestehen weiterhin Lücken. Die geprüfte `LISTBOX` ist eine ständig sichtbare Textliste mit Tastaturnavigation. |
| Clipper Tools 3 | Unter anderem fehlen `WSETMOVE()`, `WSTEP()`, `DSETNOLINE()` und `SETBELL()`. Direkter DOS-Hardwarezugriff und historische Netzwerk-APIs liegen außerhalb des Umfangs. |
| Class(y) 2.4b | Varianten wie `MESSAGE ... IS` und die Vererbung von `Get` sind eingeschränkt. `SHARED` verwendet bei Plypper einen gemeinsamen Wert. Der gemessene DOS-Lauf liefert nach der Zuweisung weiter `NIL`. [Fall 63](../referenz/dos/fall63) |

`CALL` bindet ein in Plypper verfügbares Ziel ein. Für Aufrufe von DOS-Assembler wird dessen Funktionalität als Plypper-Routine oder Laufzeitfunktion bereitgestellt. `RUN` verwendet die Shell des Hostsystems. `SET VIDEOMODE` schaltet die IDE-Ausgabe zwischen Textmodus 3 und der Grafikfläche für Modus 18 um. Die Grafikfläche stellt vorhandenen Text mit der IDE-Schrift dar.

## Unterstützte Profile

### Class(y) 2.4b

`#include "class(y).ch"` aktiviert den Class(y)-Dialekt. plypper
kompiliert Klassen und ihre Methoden direkt in `.ply`-Bytecode. Den
Programm-PRG beim Kompilieren zuerst angeben, gefolgt von den Modulen,
die Klassen definieren. `plypper run` führt den Bytecode aus.
`plypper bundle` baut daraus eine eigenständige EXE. Bytecode aus
früheren plypper-Versionen läuft mit dieser Runtime weiter.

Geprüft sind Instanz- und Klassenvariablen, Klassenmethoden,
`InitClass()`, `New()`, `BasicNew()`, einfache und mehrfache Vererbung, `Super`,
`EXPORT:`, `PROTECTED:`, `HIDDEN:`, Parameter per Referenz sowie
`Class`, `ClassName`, `IsKindOf()` und `Perform()`. `READONLY` und `RO`
begrenzen Schreibzugriffe auf Instanz- und Klassenvariablen. Die Abnahme
umfasst getrennte Klassenvariablen pro Unterklasse, die Reihenfolge
der Methodensuche und den Zugriff über den Namen einer Oberklasse.
Ein Zusatz wie `, (Argumente)` an einer `METHOD`-Definition ruft die
Oberklassenmethode vor dem Methodenrumpf auf. [Oberklassenaufrufe](../referenz/dos/fall85)
`SHARED`-Klassenvariablen halten einen Wert für die deklarierende Klasse
und ihre Unterklassen. Im getesteten Class(y)-DOS-Lauf blieben sie nach
Zuweisungen `NIL`. `METACLASS` unterstützt benutzerdefinierte Eigenschaften
und Methoden auf dem Klassenobjekt. [SHARED-Klassenvariablen](../referenz/dos/fall63) · [Metaklassen](../referenz/dos/fall65)

[Instanzen und Nachrichten](../referenz/dos/fall60) · [Klassenvariablen](../referenz/dos/fall61) · [Mehrfachvererbung](../referenz/dos/fall62) · [READONLY](../referenz/dos/fall84)

### SuperClass

Quellen mit `#include "SUPERCLS.CH"` laden den vorhandenen SuperClass-Header
über das Include-Verzeichnis. In der IDE und bei `compile --project` steht es
in `build.includeDirectories` der Projektdatei. Für direkte Compileraufrufe
gibt es `-I /pfad/zu/INCLUDE`. Die Runtime stellt die vom Header verwendeten
Funktionen zur Klassen- und Objektbildung bereit. Geprüft sind getrennte
Instanzen, geschützte und schreibgeschützte Felder, Nachrichten mit
Referenzparametern, Vererbung, `SuperBlock()`, `OClone()` und das Umbenennen
und Entfernen geerbter Mitglieder. Eine gesperrte Feldzuweisung liefert im
geprüften Profil `"protected"` und lässt den Feldwert erhalten.

Der optionale DOS-Vergleich verwendet eine lokal bereitgestellte
SuperClass-Installation. Die Fehlerpfade beim externen Aufruf geschützter und
privater Methoden sind offen. [SuperClass-Referenz](../referenz/dos/fall99)

### OOP-Textoberfläche

Für Projekte mit dem lokal bereitgestellten `OOP.CH` kann Plypper den Textdesktop,
Popup-Menüs und die Ja/Nein-Entscheidung im 80×25-Raster ausführen. Die
Kompatibilität umfasst die Menüauswahl per Tastatur, die Anzeige des Filterdialogs
und die Rückkehr aus der Artikelliste zum Hauptmenü. `TBrowse`
unterstützt dafür auch numerische DBF-Spalten, `ColorSpec`, `DefColor` und
horizontales Verschieben. Der Abgleich verwendet CP437-Zeichen und VGA-Farbattribute.
Bearbeitungsmasken können Dezimalpreise direkt in DBF-Feldern ändern. OOP
aktiviert beim Start `SET CONFIRM`. Strg+Ende übernimmt die Eingabe im aktiven
Feld und beendet `READ`. Esc verwirft die Eingabe im aktiven Feld.
`TBrowse:RefreshAll()` behält nach dem Anlegen eines Artikels oder nach
`DELETE` und `PACK` die markierte Bildschirmzeile bei, soweit die verbleibenden
Datensätze sie füllen.
Dateiauswahl und die Druck- und Protokollbefehle sind außerhalb dieses Profils.

### CA-Clipper 5.3

Der Compiler unterstützt einen impliziten Programmeinstieg sowie explizite `PROCEDURE`- und `FUNCTION`-Definitionen, modulinterne Routinen und datei- oder routinenbezogene Variablen mit `STATIC`. Dazu kommen `LOCAL`, `PUBLIC`, `PRIVATE` und `MEMVAR`. Eine Routine kann Parameter in ihrer Signatur oder mit `PARAMETERS` deklarieren. Argumente lassen sich mit `@Variable` und in `DO … WITH` per Referenz übergeben. Zur Ablaufsteuerung gehören `IF … ELSEIF … ELSE … ENDIF`, `DO CASE`, `DO WHILE`, `FOR … NEXT`, `LOOP`, `EXIT` und `IIF()`. `BEGIN SEQUENCE`, `BREAK` und `RECOVER USING` fangen auch Abbrüche aus aufgerufenen Routinen und Codeblöcken ab. Bei einer Division durch null kann `ERRORBLOCK()` das Fehlerobjekt an `RECOVER` weitergeben oder einen Ersatzwert zurückgeben.

Ausdrücke können mehrdimensionale Arrays mit einsbasiertem Zugriff, Zeichenketten, Ganz- und Dezimalzahlen, Datumswerte, logische Werte und `NIL` verwenden. Arithmetik, Kurzschlussauswertung von `.AND.` und `.OR.`, Zeichenkettenvergleiche mit `SET EXACT`, Zuweisungsketten und Operatoren wie `+=` und `++` sind implementiert. `STR()`, `STRZERO()`, `VAL()`, `ROUND()` und `SET DECIMALS` unterstützen die getesteten Clipper-Zahlenformate. Codeblöcke können mehrere Ausdrücke auswerten und lokale Variablen aus ihrem Erzeugungskontext verwenden. Der Laufzeit-Makrooperator `&` wertet Ausdrücke aus und löst dynamische Variablen- und Feldnamen auf. Arrayfunktionen wie `ASCAN()`, `AEVAL()` und `ASORT()` nehmen Codeblöcke an. Parameterlisten und Ausdrücke in einem Block können mit einem Semikolon am Zeilenende fortgesetzt werden. [Mehrzeilige Codeblöcke](../referenz/dos/fall46)

Der Präprozessor verarbeitet `#include`, objekt- und funktionsartige `#define`-Makros mit Beachtung der Groß- und Kleinschreibung, `#undef`, `#ifdef`, `#ifndef`, `#else`, `#endif`, `#command`, `#xcommand`, `#translate` und `#xtranslate` mit einfachen Ausdrucks- und Listenmarkern sowie optionalen Klauseln. plypper lädt den eigenen Header `STD.CH` automatisch. Er übersetzt unter anderem `APPEND BLANK`, `GO`, `SKIP`, `SELECT`, `?` und `??` in Funktionsaufrufe. Der Compiler verarbeitet die Optionen von `USE` und mehrere Feldzuweisungen in einem `REPLACE`. Zusätzliche Include-Verzeichnisse lassen sich mit `-I` angeben. Quellen, Dateiausgabe und Diagnosen verwenden CP437. `-w` aktiviert die Warnungen. [plypper-Header](../plypper/include/STD.CH) · [CA-Clipper 5.3 zum Präprozessor](https://harbour.github.io/ng/c53g01c/ng12000b.html)

Die Runtime unterstützt mehrere DBF-Arbeitsbereiche, `FIELD`-Deklarationen, `alias->feld`, `alias->(Ausdruck)` und Tabellenrelationen. OEM-DBF-Tabellen können Zeichenfelder, logische Felder, Dezimal- und Ganzzahlfelder, Datum und Memos im DBT-Begleitformat enthalten. Mehrere aufsteigende oder absteigende NTX-Indizes über Felder oder zusammengesetzte Zeichen-, Zahlen- und Datumsausdrücke können gleichzeitig offen sein. `INDEX ON … TO … DESCENDING` legt einen absteigenden Index an und lässt sich mit `UNIQUE` kombinieren. `SET ORDER` wählt den aktiven Index aus. Anfügen und Änderungen aktualisieren alle geöffneten NTX-Dateien. `SEEK`, `SET SOFTSEEK`, `SET FILTER`, `LOCATE`, `CONTINUE`, `DELETE`, `RECALL`, `SET DELETED`, `PACK`, `REINDEX` und `ZAP` sind in den dokumentierten Profilen abgenommen. [Absteigende NTX-Indizes](../referenz/dos/fall39)

`APPEND FROM` fügt DBF-Datensätze einer geöffneten Tabelle hinzu. `COPY TO` exportiert Datensätze aus der aktuellen Tabelle. Beide verstehen `FIELDS`, `FOR`, `WHILE`, `NEXT`, `RECORD`, `REST`, `ALL` und die Auswahl des Treibers mit `VIA`. [DBF-Import und -Export](formate.md#dbf-importieren-und-exportieren)

### DBFCDX

`REQUEST DBFCDX`, `USE … VIA "DBFCDX"` und `RDDSETDEFAULT()`
wählen den Treiber für DBF mit CDX-Tags und FPT-Textmemos. Der
Treiber lädt strukturelle CDX-Dateien beim Öffnen der Tabelle.
`INDEX ON … TAG … TO …` und `SET INDEX TO` unterstützen separate
CDX-Dateien. `SET ORDER TO TAG` wählt einen Tag aus. Indizes können
Zeichenketten, Zahlen, Datumswerte und logische Werte sowie
zusammengesetzte Ausdrücke verwenden. Eindeutige, absteigende und
bedingte Tags sind im Referenzprofil abgenommen.

Die Fälle 66 bis 69 tauschen DBF-, CDX- und FPT-Dateien mit
CA-Clipper 5.3 aus. Die Laufzeit verwendet 512-Byte-CDX-Seiten
und vergleicht Zeichenschlüssel nach CP437-Bytes.
[DBFCDX-Dateiaustausch](../referenz/dos/fall66) · [Schlüsseltypen](../referenz/dos/fall67) · [Separate CDX-Dateien](../referenz/dos/fall68) · [Bedingte Tags](../referenz/dos/fall69)

Bei `USE … SHARED` koordinieren sich plypper-Prozesse über das Verzeichnis `.<Dateiname>.plypper-locks` neben der DBF. `RLOCK()` sperrt einen Datensatz, `FLOCK()` die Tabelle und `UNLOCK` gibt die Sperren frei. Gemeinsame Schreibzugriffe erfordern eine Sperre und berücksichtigen die bereits gespeicherten Änderungen anderer Prozesse. Für den Austausch mit Clipper werden die Dateien nach dem Schließen übergeben. Bei einem Prozessabbruch setzt plypper DBF, DBT und beteiligte NTX-Dateien anhand des Journals `.<Dateiname>.plypper-journal` neben der DBF zurück. Der Wiederanlauftest deckt verteilte NTX-Dateien sowie FPT mit einem strukturellen und einem externen CDX ab.

`DBEVAL()` unterstützt Aktionen und Bedingungen mit `FOR`, `WHILE`, `NEXT`, `RECORD` und `REST`. `COUNT`, `SUM`, `AVERAGE` und `REPLACE ALL` decken die geprüften Auswertungen und Sammeländerungen ab.

Die Textmaske unterstützt `CLS`, `@ … SAY`, `GET`, `READ SAVE`, `VALID` und `WHEN`. GETs binden lokale und dynamische Variablen, Arrayelemente oder DBF-Felder. Bearbeitbar sind Zeichenketten, Ganzzahlen, Dezimalwerte, logische Werte und Datumswerte im dokumentierten Maskenprofil. Dazu kommen `SET CONFIRM`, `SET ESCAPE`, `LASTKEY()`, `UPDATED()` und `SAVESCREEN()`. `SETCOLOR()`, `SET COLOR TO` und `SAY … COLOR` setzen VGA-Attribute, einschließlich blinkender Zeichen im Tk-Textfenster. CA Tools kann überlappende Textfenster mit `WOPEN()`, `WSELECT()`, `WCLOSE()` und `WACLOSE()` verwalten. `WROW()`, `WCOL()`, `WLASTROW()`, `WLASTCOL()` und `SCREENSIZE()` fragen die Fensterabmessungen ab. `WBOX()` und `WFORMAT()` begrenzen den beschreibbaren Bereich. `WSETSHADOW()` färbt die Schatten neuer Fenster. `WMOVE()` und `WCENTER()` verschieben Fenster innerhalb der mit `WBOARD()` und `WMODE()` festgelegten Grenzen. `GETINPUT()` und `GETSECRET()` öffnen einzelne Textfelder mit optionaler Eingabeaufforderung. `GETSECRET()` zeigt Sternchen an. `READINSERT()`, `SET(_SET_INSERT)` und Einfg schalten zwischen Einfügen und Überschreiben um. [Fall 81](../referenz/dos/fall81)

`@ … PROMPT` und `MENU TO` bilden Textmenüs mit Pfeiltasten, Auswahl per Anfangsbuchstabe und optionalem Umlauf mit `SET WRAP`. `@ Zeile, Spalte` setzt die Cursorposition. `WAIT` zeigt einen Text und wartet auf eine Taste. [Fall 83](../referenz/dos/fall83)

`ACHOICE()` zeigt scrollbare Listen mit freigegebenen und gesperrten Einträgen. Pfeil-, Bild- und Positionstasten sowie Anfangsbuchstaben ändern die Auswahl. Ohne Benutzerfunktion liefert Enter die Listenposition und Esc `0`. Mit Benutzerfunktion steuern die Rückgabewerte aus `ACHOICE.CH` Auswahl, Abbruch, Fortsetzung, Buchstabensuche und Neuzeichnen. [Fall 87](../referenz/dos/fall87) · [Fall 88](../referenz/dos/fall88)

`DBEDIT()` zeigt die aktuelle DBF in einem scrollbaren Tabellenfenster. Ohne Benutzerfunktion bleibt bei Enter und Esc der zuletzt sichtbare Datensatz positioniert. Eine Benutzerfunktion erhält den Modus und die aktuelle Spalte und kann das Fenster beenden, fortsetzen oder die Daten mit `DE_REFRESH` neu einlesen. `DBEDIT.CH` enthält die Konstanten. Standardspalten und Spaltenausdrücke können Picture-Masken, mehrzeilige Kopf- und Fußzeilen sowie waagrechte und senkrechte Trennzeichen verwenden. Die Optionen lassen sich für das ganze Fenster oder je Spalte angeben. [Fall 89](../referenz/dos/fall89) · [Fall 90](../referenz/dos/fall90) · [Fall 91](../referenz/dos/fall91)

`MEMOEDIT()` bearbeitet Zeichenketten und DBF-Memofelder. Strg+W gibt den bearbeiteten Text zurück. Esc gibt den ursprünglichen Text zurück. Der Lesemodus erlaubt das Scrollen. Das Programm kann Fenster, Startposition, Umbruchbreite und Tabulatorgröße vorgeben und über eine Benutzerfunktion Tasten umbelegen. Die Konstanten dafür stehen in `MEMOEDIT.CH`. [Fall 92](../referenz/dos/fall92)

`@ nTop, nLeft, nBottom, nRight GET xAuswahl LISTBOX aEintraege` fügt einem `READ`-Formular eine sichtbare Textliste hinzu. Pfeil hoch und runter sowie Anfangsbuchstaben verschieben die Markierung. Die Liste bindet eine numerische Listenposition oder einen Zeichenwert. Einträge können aus Text oder aus Paaren von Anzeigetext und Auswahlwert bestehen. Im geprüften Profil unterstützt die Liste `WHEN`- und `VALID`-Ausdrücke, `CAPTION` als Beschriftung und `COLOR` mit sieben Farbangaben. [Fall 93](../referenz/dos/fall93)

`@ … BOX` zeichnet Rahmen mit optionaler Füllung und Farbe. `@ … CLEAR TO` löscht einen Bildschirmbereich in der aktuellen Textfarbe. [Fall 86](../referenz/dos/fall86)

`FCREATE()`, `FOPEN()`, `FREAD()`, `FREADSTR()`, `FWRITE()`, `FSEEK()`, `FCLOSE()`, `FERROR()`, `FERASE()`, `FRENAME()` und `FILE()` decken die geprüften Dateioperationen ab. `FILEIO.CH` wird mitgeliefert. `SET DEFAULT` und `SET PATH` steuern die Suche nach DBF- und NTX-Dateien und die Funktion `FILE()`. `SET.CH` liefert die Konstanten für Suchpfade und die geprüften Datums-, Anzeige- und Datenbankoptionen von `SET()`. [Dateisuche und Vorgabepfad](../referenz/dos/fall50)

`TBrowseDB()` und `TBColumnNew()` unterstützen Objektzugriffe mit `:`, sichtbare Spalten mit Zeichenketten aus Codeblöcken sowie zeilen- und seitenweise Navigation. Die Tastatur ist über `INKEY(0)` verfügbar. `SETKEY()`, `SAVESETKEY()` und `RESTSETKEY()` verwalten die beim `READ` genutzten Tastenzuordnungen. `SAVEGETS()` und `RESTGETS()` sichern und laden die dynamische GET-Liste. `SAVECURSOR()` und `RESTCURSOR()` speichern Position und Cursorform. [Eingabezustand](../referenz/dos/fall64)

Argument- und Bereichsfehler bei den geprüften Operatoren, Arrayzugriffen und Laufzeitfunktionen liefern ein Clipper-Fehlerobjekt an `ERRORBLOCK()`. Der Block kann erlaubte Ersatzwerte zurückgeben oder mit `BREAK()` an `RECOVER` übergeben. [Fehlerobjekte](../referenz/dos/fall49) Bei den geprüften DBFNTX-Öffnungsfehlern kann der Fehlerblock eine Standardreaktion wählen oder den Zugriff wiederholen. [DBFNTX-Fehler](../referenz/dos/fall52)

### Clipper Tools 3

Die Referenzfälle und Originalbeispiele prüfen die folgenden Tools-Funktionen in den dokumentierten Varianten. Referenzübergabe mit `CSETREF()` ist unter anderem für `POSCHAR()`, `CHARSORT()`, `JUSTLEFT()`, `REPLALL()`, `WORDREPL()` und `CHARRELREP()` abgenommen. [Handbuch zu CA-Clipper Tools 3](https://harbour.github.io/doc/clct3.html)

| Bereich | Funktionen |
| --- | --- |
| Zeichen und Byteoperationen | `ADDASCII`, `ASCPOS`, `VALPOS`, `CHARADD`, `CHARAND`, `CHAREVEN`, `CHARLIST`, `CHARMIRR`, `CHARMIX`, `CHARNOLIST`, `CHARNOT`, `CHARODD`, `CHARONE`, `CHARONLY`, `CHAROR`, `CHARREM`, `CHARREPL`, `CHARSWAP`, `CHARXOR` |
| Segmentieren und suchen | `AFTERATNUM`, `ATADJUST`, `ATNUM`, `ATREPL`, `ATTOKEN`, `BEFORATNUM`, `CSETATMUPA`, `LIKE`, `NUMAT`, `NUMTOKEN`, `POSALPHA`, `POSLOWER`, `POSRANGE`, `POSUPPER`, `SETATLIKE`, `STRDIFF`, `TOKEN`, `TOKENAT`, `TOKENEND`, `TOKENINIT`, `TOKENLOWER`, `TOKENNEXT`, `TOKENSEP`, `TOKENUPPER`, `SAVETOKEN`, `RESTTOKEN`, `STRSWAP`, `WORDONE`, `WORDONLY`, `WORDSWAP`, `WORDTOCHAR` |
| Füllen, kürzen, ersetzen und sortieren | `CENTER`, `CHARSORT`, `COUNTLEFT`, `COUNTRIGHT`, `CSETREF`, `PADLEFT`, `PADRIGHT`, `POSCHAR`, `POSDEL`, `POSDIFF`, `POSEQUAL`, `POSINS`, `POSREPL`, `RANGEREM`, `RANGEREPL`, `REMALL`, `REMLEFT`, `REMRIGHT` |
| Zahlen und Bits | `CTON`, `NTOC`, `NUMAND`, `NUMNOT`, `NUMOR`, `NUMXOR`, `NUMLOW`, `NUMHIGH`, `NUMROL`, `NUMMIRR`, `NUMCOUNT`, `SETBIT`, `CLEARBIT`, `ISBIT`, `ASCIISUM` |
| Datenbankinformationen | `DATATYPE`, `DBFDSKSIZE`, `DBFSIZE`, `FIELDDECI`, `FIELDNUM`, `FIELDSIZE`, `FIELDTYPE` |
| Finanzmathematik | `FACT`, `FV`, `PAYMENT`, `PERIODS`, `PV`, `RATE` |
| Mathematik | `ACOS`, `ACOT`, `ASIN`, `ATAN`, `ATN2`, `CEILING`, `CELSIUS`, `COS`, `COT`, `DTOR`, `EXPONENT`, `FAHRENHEIT`, `FLOOR`, `GETPREC`, `LOG10`, `MANTISSA`, `PI`, `RTOD`, `SETPREC`, `SIGN`, `SIN`, `TAN` |
| Kalender | `ADDMONTH`, `BOM`, `EOM`, `BOQ`, `EOQ`, `BOY`, `EOY`, `CTODOW`, `CTOMONTH`, `DMY`, `DOY`, `ISLEAP`, `LASTDAYOM`, `MDY`, `NTOCDOW`, `NTOCMONTH`, `QUARTER`, `WEEK`, `WOM` |
| Zeit | `TIMETOSEC`, `SECTOTIME`, `TIMEVALID` |
| Dateiwerkzeuge | `TEMPFILE`, `TRUENAME`, `FILESEEK`, `SAVEFSEEK`, `RESTFSEEK`, `FILENAME`, `FILEATTR`, `FILESIZE`, `FILEDATE`, `FILETIME`, `FILESTR`, `FILECOPY`, `FILECOPEN`, `FILECCLOSE`, `FILECCONT`, `FILECDATI`, `FILEAPPEND`, `FILEMOVE`, `FILECHECK`, `STRFILE`, `FILEDELETE`, `SETFCREATE`, `CSETSAFETY` |
| Zeichenrelationen und Ausrichtung | `CHARRELA`, `CHARRELREP`, `CHARSPREAD`, `EXPAND`, `JUSTLEFT`, `JUSTRIGHT`, `REPLALL`, `REPLLEFT`, `REPLRIGHT`, `TABEXPAND`, `TABPACK`, `WORDREPL` |
| Packformate | `CHARPACK`, `CHARUNPACK` | [Fall 45](../referenz/dos/fall45) |
| System und Laufwerke | `DISKNAME`, `DISKCHANGE`, `DISKFREE`, `DISKTOTAL`, `DISKREADY`, `DISKREADYW`, `DISKSTAT`, `DRIVETYPE`, `DISKTYPE`, `FLOPPYTYPE`, `NETDISK`, `NUMDISKL`, `NUMDISKF`, `NUMDISKH`, `VOLSERIAL`, `NUMFILES`, `FILESMAX`, `FILESFREE`, `GETCOUNTRY`, `OSVER`, `ENVPARAM`, `GETENV`, `SSETBREAK`, `SSETVERIFY` | [Fall 80](../referenz/dos/fall80) |
| Verzeichnisse und Metadaten | `DIRCHANGE`, `DIRMAKE`, `DIRNAME`, `DIRREMOVE`, `FILEVALID`, `SETFATTR`, `SETFDATI` | [Fall 48](../referenz/dos/fall48) |
| Prüfwerte und Konvertierung | `BITTOC`, `CHECKSUM`, `CTOBIT`, `CTOF`, `FTOC`, `HEXTOSTR`, `LTOC`, `LTON`, `STRTOHEX`, `XTOC` |
| Laufzeitprofile | `CSETDATE`, `CSETDECI`, `CSETDEFA`, `CSETKEY`, `CSETPATH`, `CSETALL`, `CSETCENT`, `CSETCONF`, `CSETDELE`, `CSETESCA`, `CSETEXAC`, `CSETEXCL`, `CSETSOFT`, `CSETUNIQ` |
| Eingabe | `COUNTGETS`, `CURRENTGET`, `CSETCURS`, `DSETTYPE`, `GETFLDCOL`, `GETFLDROW`, `GETFLDVAR`, `KEYREAD`, `KEYSEND`, `NUMFKEY`, `SETLASTKEY` |
| Allgemeine Funktionen | `BLANK`, `COMPLEMENT`, `MILLISEC`, `NUL`, `RAND`, `RANDOM`, `TOOLVER` |
| Textspeicher und Farbe | `CHARWIN`, `CLEARSLOW`, `CLEARWIN`, `GETCLEARA`, `GETCLEARB`, `SCREENMARK`, `SETCLEARA`, `SETCLEARB`, `INVERTATTR`, `INVERTWIN`, `SAYDOWN`, `SAYMOVEIN`, `SAYSPREAD`, `CLEAREOL`, `COLORREPL`, `COLORTON`, `COLORWIN`, `FILESCREEN`, `NTOCOLOR`, `NUMCOL`, `SAYSCREEN`, `SCREENATTR`, `SCREENFILE`, `SCREENMIX`, `SCREENSTR`, `STRSCREEN` |
