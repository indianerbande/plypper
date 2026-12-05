# DOS-Referenz für Plypper

[English](README.md)

Mit `python referenz/plattform.py` lassen sich die portablen Referenzfälle gegen die gespeicherten DOS-Ergebnisse prüfen. Für einzelne programmatische Fälle wie 66 und 95 genügt `python referenz/programm.py fall66 fall95`. Die Testquellen und Sollwerte liegen in den Fallordnern. Ein frischer Vergleich mit CA-Clipper verwendet die unten beschriebene lokale Installation.

## Referenzlauf

Vom Projektstamm aus starten.

```sh
python3 referenz/dos/lauf.py
```

Der Runner legt für jeden Aufruf ein neues Verzeichnis in `.lokal/laeufe/` an und bindet es schreibbar als `D:` ein. Die Werkzeuginstallation liegt schreibgeschützt auf `C:`. Der Runner überträgt die Quellen mit DOS-Zeilenenden, prüft die DOS-Statusmeldungen und vergleicht die Ergebnisdatei und die Compilerdiagnosen bytegenau. Compilerprotokolle, Linkerprotokoll, Map, OBJ-Dateien und DOS-EXE bleiben im jeweiligen Laufordner. Für ein anderes vorhandenes DOSBox-X lässt sich der Programmpfad mit `--emulator` angeben.

## Fall 01

`CLIPPER MAIN.PRG /N /W` und `CLIPPER SUPPORT.PRG /N /W` erzeugen zwei OMF-Objekte. `BLINKER @MAIN.LNK` bindet sie mit `CT.LIB` und der Clipper-Runtime zu `MAIN.EXE` im DOS-MZ-Format. Die Symbol-Map enthält `CHARONLY`. Das Programm liefert DOS-Status 7.

| Prüfung | Verhalten des Originals |
| --- | --- |
| Header und Präprozessor | `REFER.CH` definiert den Befehl `RECORD`. Die Expansion ruft die im zweiten Modul definierte Prozedur `WriteResult` auf. |
| Dynamischer Variablenbereich | `AddToBase(2)` aus dem zweiten Modul liest das `PRIVATE nBase` des Aufrufers und liefert `42`. |
| Codeblock | Der Block wird mit `nOffset = 4` erzeugt. Nach der Zuweisung `nOffset := 7` liefert `Eval(bAdd, 5)` den Wert `12`. |
| Clipper Tools 3 | `CharOnly("AB", "CABAC")` liefert `ABA`. |
| Compilerwarnung | `MAIN.PRG(6)` erzeugt mit `/W` die Warnung `C1004` für `NBASE`. Der Compiler nimmt eine Memvar an und erzeugt die OBJ-Datei. |
| Fehlerfall | Die Zuweisung ohne rechte Seite in `INVALID.PRG(3)` ergibt `C2002` und DOS-Status 2. Es entsteht keine OBJ-Datei. |

Die unveränderten DOS-Dateien liegen unter [fall01/erwartet](fall01/erwartet). `RESULT.TXT` wird vom Testprogramm über die Clipper-Dateifunktionen geschrieben. Die Datenbanktreiber und der Terminaltreiber werden mitgelinkt. Datenbankzugriffe, Dateisperren und Bildschirmverhalten sind eigene Testfälle.

## Referenzfälle ab Fall 05

```sh
python3 referenz/programm.py --dos
```

Die Läufe kompilieren `CHECK.PRG` mit `CLIPPER CHECK.PRG /N /W` und verwenden denselben [Blinker-Linkplan](programm.lnk). Jeder Lauf legt Compiler- und Linkerprotokoll, Map und das Testresultat im eigenen Arbeitsverzeichnis ab. Die gespeicherten Originalprotokolle können auch ohne DOS-Installation mit `python3 referenz/programm.py` ausgewertet werden.

- Fall 05 prüft Makroexpansion, Schleifen, Verzweigungen, Referenzübergabe, `STATIC`, Zahlenausdrücke, Bildschirmzellen und eine indexierte DBF mit xBase-Befehlen. `CHECK.PRG(91)` meldet im Original `C1003` für `CODE`. [PRG und Header](fall05) · [Originalaufzeichnung](fall05/erwartet)
- Fall 06 prüft Zeichen- und Wortoperationen, Teilstrings, Füllung, Zeichenbereiche, Suche, Tokens, Zahlenkonvertierung und Bitoperationen. Dazu gehören Randfälle wie `CHARREPL` mit Kaskadierung, überlappende Suchen, leere Tokens und `POSCHAR` mit `CSETREF()`. [PRG](fall06/CHECK.PRG) · [Originalaufzeichnung](fall06/erwartet)
- Fall 07 öffnet zwei DBF-Tabellen gleichzeitig, prüft die aktuelle und die per Alias qualifizierte Arbeitsfläche und öffnet eine Tabelle anschließend unter einem anderen Alias schreibgeschützt. Die Abnahme vergleicht Feldnamen, Typen, Breiten und Nachkommastellen sowie die Bytes der Datensätze. Die reservierten DBF-Header- und Deskriptorbytes sind implementationsabhängig. [PRG](fall07/CHECK.PRG) · [Originalaufzeichnung und DBF-Dateien](fall07/erwartet)
- Fall 08 prüft Löschmarkierung, Wiederherstellung und Sichtbarkeit bei physischer und indexierter Navigation, einschließlich doppelter Schlüssel und komplett ausgeblendeter Tabellen. [Fall 08](fall08)
- Fall 09 ändert Schlüssel und Daten bei offenem NTX, fügt Datensätze hinzu und prüft `COMMIT` und die Indexreihenfolge nach dem Wiederöffnen. [Fall 09](fall09)
- Fall 10 prüft unter anderem leere Daten, die Epochengrenze, Schaltjahre, Datumsspeicherung, Formatierung und die Kalenderfunktionen der Tools. [Fall 10](fall10)
- Fall 11 schreibt und liest leere, mehrzeilige und blockübergreifende Memos im DBT-Format. Beim Original liegen Memo-Daten in 512-Byte-Blöcken. Ein einzelnes Byte `1A` beendet den Text. [Fall 11](fall11)
- Fall 12 prüft Suchmodus, Platzhalter, Ersetzen, Editierdistanz und die Referenzübergabe beim Sortieren. Der Original-Linker exportiert `BEFORATNUM`. [Fall 12](fall12)
- Fall 13 hält zwei NTX-Dateien gleichzeitig offen und prüft den Dateiaustausch nach Änderungen am primären und sekundären Schlüssel. [Fall 13](fall13)
- Fall 14 prüft einen Filter mit einer später geänderten lokalen Variable, Trefferfolgen mit `LOCATE` und `CONTINUE` und gefiltertes `SEEK`. [Fall 14](fall14)
- Fall 15 prüft den Laufzeit-Makrooperator `&` für Ausdrücke, Funktionsaufrufe, qualifizierte Felder und Zuweisungen. [Fall 15](fall15)
- Fall 16 prüft mehrdimensionale Arrays, Kopieren mit überlappenden Bereichen, `SET EXACT` bei `ASCAN()` und Arrayfunktionen mit Codeblöcken. [Fall 16](fall16)
- Fall 17 prüft Gültigkeitsbereiche, dynamische Parameter sowie Wert- und Referenzübergabe. [Fall 17](fall17)
- Fall 18 prüft Binärdateioperationen sowie die Tools-Funktionen `FILESTR()` und `FILESIZE()`. Die später geprüfte Variante von `STRFILE()` steht in [Fall 54](fall54/README.de.md). [Fall 18](fall18)
- Fall 19 bis 22 prüfen bedingte GETs und wiederholtes READ, logische und Datumsfelder, die Auswertungsreihenfolge zusammengesetzter Zuweisungen sowie GET-Bindung an DBF, Array und Memvar. [Fall 19](fall19) · [Fall 20](fall20) · [Fall 21](fall21) · [Fall 22](fall22)
- Fall 23 prüft NTX-Dateien mit Zahlen und Datum. Bei negativen Werten verwendet das Original eine invertierte Dezimalziffernkodierung. Die Abnahme liest die erzeugten Dateien in beiden Richtungen. [Fall 23](fall23)
- Fall 24 bis 26 prüfen Tools-Mathematik, VGA-Farbbytes und den Wechsel zwischen verbundenen Arbeitsbereichen. [Fall 24](fall24) · [Fall 25](fall25) · [Fall 26](fall26)
- Fall 27 und 28 prüfen die Token-Umgebung und dateiweite statische Variablen. [Fall 27](fall27) · [Fall 28](fall28)
- Fall 29 prüft das physische Entfernen markierter Datensätze, die Neuerstellung eines Index und das Zurücksetzen der Tabelle. `PACK` erhält die vorhandene DBT, während `ZAP` sie leert. [Fall 29](fall29)
- Fall 33 prüft drei zusammengesetzte NTX-Schlüssel und Änderungen an ihren Feldern. Clipper liest sowohl die von plypper erzeugten Dateien als auch die Originaldateien nach einem Update durch plypper. [Fall 33](fall33)
- Fall 34 prüft exklusive und geteilte DBF-Arbeitsbereiche, Sperren und die Sichtbarkeit indexierter Änderungen nach Wiederöffnen. Sperrkonflikte zwischen plypper-Prozessen und Wiederanlauf nach Prozessabbruch sind separate Tests. [Fall 34](fall34) · [Mehrprozesstest](../../tests/test_shared_database.py) · [Wiederanlauf](../../tests/test_database_commit.py)
- Fall 35 prüft Zeichenrelationen, Wortersetzung, Längenausgleich, Bitmasken, Prüfsummen und die Übergabe per Referenz. [Fall 35](fall35)
- Fall 36 prüft verschachtelte `SEQUENCE`-Blöcke, die Clipper-Daten des Fehlers bei Division durch null und die Rückkehr mit Ersatzwert. [Fall 36](fall36)
- Fall 37 prüft eindeutige NTX-Schlüssel, Navigation relativ zu ausgelassenen Datensätzen und den beidseitigen Dateiaustausch. [Fall 37](fall37)
- Fall 38 prüft Zellpaare aus Zeichen und VGA-Attribut sowie Farbkonvertierung, Ausgabe und Löschen bei unverändertem Cursor. Die Modusfunktionen des erweiterten DOS-Treibers `CTUS.OBJ` brauchen einen separaten Abnahmelauf. [Fall 38](fall38) · [Originalhandbuch zum erweiterten Treiber](https://harbour.github.io/doc/clct3.html)
- Fall 39 prüft absteigende NTX-Indizes und den Austausch aktualisierter Dateien in beide Richtungen. [Fall 39](fall39/README.de.md)
- Fall 40 prüft mit der ursprünglichen US/Kanada-Ausgabe von Clipper Tools 3.0 die Zeichenklassifizierung für alle 256 Bytewerte sowie Suchumkehr, Startversatz und Bytebereiche. [Fall 40](fall40/README.de.md)
- Fall 41 prüft mit derselben Bibliothek das Packen und Auflösen von Tabulatoren einschließlich Füllbytes, Anführungszeichen und DOS-Zeilenumbrüchen. [Fall 41](fall41/README.de.md)
- Fall 42 prüft die englischen Tages- und Monatsnamen nach ihrer Nummer mit `NTOCDOW()` und `NTOCMONTH()`. [Fall 42](fall42/README.de.md)
- Fall 43 prüft die Bytefolgen von `FTOC()`, `CTOF()` und `XTOC()`, einschließlich vorzeichenbehafteter Null und leerem Datum. [Fall 43](fall43/README.de.md)
- Fall 44 prüft Namenspräfixe und ausgeschriebenen Datumstext mit der für Clipper 5.3 vorgesehenen Bibliothek aus Tools 3.0b. [Fall 44](fall44/README.de.md)
- Fall 45 prüft die beiden Packformate sowie die kurzen Grenzfälle von `CHARPACK()` und `CHARUNPACK()` mit Tools 3.0b. [Fall 45](fall45/README.de.md)
- Fall 46 prüft mehrzeilige Codeblöcke und die Auswertung verschachtelter und zurückgegebener Blöcke. [Fall 46](fall46/README.de.md)
- Fall 47 prüft gemeinsam Dateisuche, Metadaten, Kopieren, Anhängen und Verschieben. [Fall 47](fall47/README.de.md)
- Fall 48 prüft Verzeichnisse, DOS-Dateinamen, Dateimetadaten und einen offenen NTX-Index beim Verzeichniswechsel auf einem FAT12-Abbild. [Fall 48](fall48/README.de.md)
- Fall 49 prüft Fehlerobjekte für Operatoren und Arrayzugriffe sowie Ersatzwerte aus dem Fehlerblock. [Fall 49](fall49/README.de.md)
- Fall 50 vergleicht Vorgabeverzeichnis und Suchpfade bei DBF, NTX und Dateiabfragen. [Fall 50](fall50/README.de.md)
- Fall 51 prüft die gemeinsam genutzten Datums-, Anzeige- und Datenbankoptionen von `SET()` und ihren Befehlen. [Fall 51](fall51/README.de.md)
- Fall 52 prüft DBFNTX-Fehlerobjekte, Standardreaktionen und einen erfolgreichen erneuten Öffnungsversuch. [Fall 52](fall52/README.de.md)
- Fall 53 prüft Datei- und Zeichenkettenprüfsummen, Zeitstempel beim Kopieren und die Kopierstatusfunktionen auf einem FAT12-Abbild. [Fall 53](fall53/README.de.md)
- Fall 54 prüft Schreibposition, Dateierstellung, Überschreibschutz und Löschen auf FAT12 mit Tools 3.0b. [Fall 54](fall54/README.de.md)
- Fall 55 vergleicht Trigonometrie, Achsenwerte und den Präzisionsschalter der Clipper Tools. [Fall 55](fall55/README.de.md)
- Fall 56 prüft Trenner, gesicherte Token- und Dateisuchen sowie Referenzübergabe bei `STRSWAP()`. [Fall 56](fall56/README.de.md)
- Fall 30 prüft Datenbankauswertungen und Sammeländerungen mit Filtern und begrenztem Datensatzbereich. [Fall 30](fall30)
- Fall 31 und 32 prüfen das Zahlenformat und die dazugehörige numerische Eingabemaske mit Dezimalstellen und Vorzeichen. [Fall 31](fall31) · [Fall 32](fall32)
- Fall 97 prüft `APPEND FROM` und `COPY TO` mit DBFNTX, Feldlisten, Datensatzauswahl, Indexreihenfolge, Filtern und Löschmarkierungen. [Fall 97](fall97/README.de.md)
- Fall 98 prüft den DBF-Transfer zwischen DBFNTX und DBFCDX, vergleicht Fehlerobjekte und liest die erzeugten Dateien in beiden Laufzeiten. [Fall 98](fall98/README.de.md)
- Fall 99 prüft den SuperClass-Kern mit Instanzen, Feldschutz, Referenzparametern, Vererbung und geklonten Objekten. [Fall 99](fall99/README.de.md)
- Die Fälle 100 bis 103 prüfen `SDF` und `DELIMITED`, `COPY STRUCTURE EXTENDED`, `SORT`, Druck- und Bildschirmausgabe, Konsoleneingaben sowie CDX-Bereichsgrenzen und Tag-Löschung. [Fall 100](fall100) · [Fall 101](fall101) · [Fall 102](fall102) · [Fall 103](fall103)
- Die Fälle 104 bis 112 prüfen `TOTAL`, `JOIN`, `UPDATE`, MEM-Dateien, Formatprozeduren und `SET`-Optionen, vier GET-Steuerelemente, Datensatzauswahl und Report-/Label-Dateien. Die Prüfläufe vergleichen je nach Fall auch DBF-Datensätze, MEM-Werte, Bildschirmzellen sowie Text- und Druckdateien. [Fall 104](fall104) · [Fall 105](fall105) · [Fall 106](fall106) · [Fall 107](fall107) · [Fall 108](fall108) · [Fall 109](fall109) · [Fall 110](fall110) · [Fall 111](fall111) · [Fall 112](fall112)
- Fall 113 vergleicht die Datensatzposition und Feldwerte in den mit `EVAL` und `EVERY` definierten Fortschrittsaufrufen von `INDEX` und `REINDEX`. [Fall 113](fall113)
- Fall 114 prüft Fehlerblock und Programmstatus nach einem unzulässigen Aufruf einer geschützten SuperClass-Methode. [Fall 114](fall114)
- Die Fälle 115–119 vergleichen Class(y)-Aliasse, direkte Methodenaufrufe und Weiterleitungen, skalare Werte und Symbole, vier Clipper-Systemklassen, einen alternativen Konstruktor mit Delegation und die Auswahl geerbter Nachrichten. [Fall 115](fall115) · [Fall 116](fall116) · [Fall 117](fall117) · [Fall 118](fall118) · [Fall 119](fall119)
- Die Fälle 120–124 vergleichen Fehlerobjekte, Aliasse auf Klassenebene, qualifizierte Instanzfelder, GET- und Browse-Abläufe sowie Objektbeschreibungen. [Fall 120](fall120) · [Fall 121](fall121) · [Fall 122](fall122) · [Fall 123](fall123) · [Fall 124](fall124)
- Fall 125 prüft Flipper-Grafikmodi, Zeichnen, Bildkopien, Ausschnitte und Diagrammdaten. [Fall 125](fall125/README.de.md)
- Die Fälle 126–129 prüfen PIC-Dateien, Schriften, Zeichnen und Skalierung sowie grafische Menüs. [Fall 126](fall126/README.de.md) · [Fall 127](fall127/README.de.md) · [Fall 128](fall128/README.de.md) · [Fall 129](fall129/README.de.md)
- Fall 130 prüft lineare Regression und wissenschaftliche Notation. [Fall 130](fall130/README.de.md)
- [Fall 131 · CAD-Ebenen, Objekte und Zeichnungsdateien](fall131/README.de.md)
- [Fall 132 · Diagrammanalyse und Eingabegrenzen](fall132/README.de.md)
- [Fall 133 · Drucker- und Plottergrafik](fall133/README.de.md)
- [Fall 134 · Tastaturmakros, Mausposition und gesicherte Ansichten](fall134/README.de.md)
- [Fall 135 · Logische Adapter und CGA-Bilddateien](fall135/README.de.md)
- [Fall 136 · Fensterbewegung mit Rollen](fall136/README.de.md)
- [Fall 137 · VGA-Seiten, Palette und Schriften](fall137/README.de.md)
- [Fall 138 · BIOS-Tastatur und Eingabefelder](fall138/README.de.md)
- [Fall 139 · Druckausgabe, Spooler und Systemschalter](fall139/README.de.md)
- [Fall 140 · Konvertierung, Prüfsummen, Dateien und DOS-Uhr](fall140/README.de.md)
- [Fall 141 · CT.CH, Schreibschutz, Bildschirmuhr und Zeitgeber](fall141/README.de.md)
- [Fall 142 · Tastaturregeln aus CT.CH](fall142/README.de.md)
- [Fall 143 · Datenträgerkennung und FAT-Prüfsumme](fall143/README.de.md)
- [Fall 144 · TPC-Profile, Übertragungspakete und Serienbriefe](fall144/README.de.md)
- [Fall 145 · TPC-Tabellenansichten und DBF-Operationen](fall145/README.de.md)
- [Fall 146 · TPC-Dialoge, Tastatur und Textbildschirm](fall146/README.de.md)
- [Fall 147 · TPC-Dateien, Verzeichnisse und Dateiauswahl](fall147/README.de.md)
- [Fall 148 · OOP-Eingabe und Plischkas Lagerfilter](fall148/README.de.md)
- [Fall 149 · OOP-Pfadfunktionen und Typumwandlung](fall149/README.de.md)
- [Fall 150 · Dateiauswahl und Laufwerke](fall150/README.de.md)
- [Fall 151 · Tabellen, Datensätze und Ressourcen](fall151/README.de.md)
- [Fall 152 · Menüs, Fenster und Dialoge](fall152/README.de.md)
- [Fall 153 · System, Farben und Palette](fall153/README.de.md)
- [Fall 154 · OOP.CH und originaler GET-Editor](fall154/README.de.md)
- [Fall 155 · RCOOP-Tabellen, Datensätze und NTX-Indizes](fall155/README.de.md)
- [Fall 156 · RCOOP-Bildschirm- und Menüklassen](fall156/README.de.md)
- [Fall 157 · RCOOP-Systemtabellen, Benutzer, Skripte, Registry und Hilfe](fall157/README.de.md)
- [Fall 158 · RCOOP-Exporte, Header und Konfiguration](fall158/README.de.md)
- [Fall 159 · RCOOP-Dialoge, Fehlerbehandlung und DBF-Transfer](fall159/README.de.md)
- [Fall 160 · REICOM Menüs und Exportvergleich](fall160/README.de.md)
- [Fall 161 · REICOM Bildschirmdialoge und Druckerstatus](fall161/README.de.md)
- [Fall 162 · REICOM Konfiguration und DBF-Transfer](fall162/README.de.md)
- [Fall 163 · REICOM Zeichenketten und Rahmen](fall163/README.de.md)
- [Fall 164 · Benannte Fenster und Linkerexporte](fall164/README.de.md)
- [Fall 165 · Datumsumrechnung und Monitorfarben](fall165/README.de.md)
- [Fall 166 · Gelinkte DIO-Module, GET und DBF](fall166/README.de.md)
- [Fall 167 · WCL-Verzeichniseinstellungen mit Escape](fall167/README.de.md)
- [Fall 168 · DIO4CL52 · Benannte Fenster](fall168/README.de.md)
- [Fall 169 · DIO4CL52 · Menüebenen, Cursor und Prüfsumme](fall169/README.de.md)
- [Fall 170 · DIO4CL52 · Vollständiger Link und indizierte DBF](fall170/README.de.md)
- [Fall 171 · DIO4CL52 · Datum, Version und Farbdateien](fall171/README.de.md)
- [Fall 172 · DIO4CL52 · WCL-3.1-Verzeichnisdialog](fall172/README.de.md)
- [Fall 173 · DIO4CL52 · Einfügeanzeige im GET](fall173/README.de.md)
- [Fall 174 · DIOLIB52 · Benannte Fenster und Bibliotheksexporte](fall174/README.de.md)
- [Fall 175 · DIOLIB52 · Menüebenen, Prüfsumme und gesicherter Cursor](fall175/README.de.md)
- [Fall 176 · DIOLIB52 · Vollständiger Link, Rechner und DBF](fall176/README.de.md)
- [Fall 177 · DIOLIB52 · Verzeichnisdialog aus WCL 3.0](fall177/README.de.md)
- [Fall 178 · DIOLIB52 · Einfügeanzeige im Standard-GET](fall178/README.de.md)
- [Fall 179 · DIOCLIP5 · Exportinventar und benannte Fenster](fall179/README.de.md)
- [Fall 180 · DIOCLIP5 · Menüarrays und gesicherter Cursor](fall180/README.de.md)
- [Fall 181 · DIOCLIP5 · Vollständiger Link und Rechner](fall181/README.de.md)
- [Fall 182 · DIOCLIP5 · Einfügeanzeige im Clipper-GET](fall182/README.de.md)
- [Fall 183 · DIOCLIP5 · Originales Fax-/Telex-Menü](fall183/README.de.md)
- [Fall 184 · DIOCLIP5 · Fax-/Telex-Rückfrage und Datensätze](fall184/README.de.md)
- [Fall 185 · DIOCLIP5 · Browse, Hilfe und DBF](fall185/README.de.md)
- [Fall 186 · DIOCLIP5 · Seitenkopf und Druckdatei](fall186/README.de.md)
- [Fall 187 · DIOCLIP5 · Druckerauswahl und vollständiger Druckauftrag](fall187/README.de.md)
- [Fall 188 · BASECLS · Punkte und Containerobjekte](fall188/README.de.md)
- [Fall 189 · BASECLS · Containergrenzen und Rückrufe](fall189/README.de.md)
- [Fall 190 · BASECLS · Listenausgabe und SuperClass-Vererbung](fall190/README.de.md)
- [Fall 191 · BASECLS · Farbobjekte und Palettenfelder](fall191/README.de.md)
- [Fall 192 · BASECLS · Sichern und Wiederherstellen von SET-Optionen](fall192/README.de.md)
- [Fall 193 · BASECLS · Gesicherte Bildschirmrechtecke](fall193/README.de.md)
- [Fall 194 · BASECLS · Textseiten und Ausschnitte](fall194/README.de.md)
- [Fall 195 · BASECLS · Menüleiste, Menübox und Einträge](fall195/README.de.md)
- [Fall 196 · BASECLS · Tastaturauswahl mit MenuTo und PopMenu](fall196/README.de.md)
- [Fall 197 · BASECLS · Mausfunktionen mit geladenem Treiber](fall197/README.de.md)
- [Fall 198 · BASECLS · Mausfunktionen ohne geladenen Treiber](fall198/README.de.md)
- [Fall 199 · BASECLS · DBF-Objekte und virtuelle Felder](fall199/README.de.md)
- [Fall 200 · BASECLS · Index, Wertebereich und Dictionary-Felder](fall200/README.de.md)
- [Fall 201 · BASECLS · Native Mauseinstiege](fall201/README.de.md)
- [Fall 202 · BASECLS · Zugangsprüfung des internen Klassenerzeugers](fall202/README.de.md)
- [Fall 203 · BASECLS · DBF-Arbeitsbereiche, Indizes und Relationen](fall203/README.de.md)
- [Fall 204 · BASECLS · Alt-Kurzwahl in der Menüleiste](fall204/README.de.md)
- [Fall 205 · BASECLS · Kurzwahl und Menünavigation](fall205/README.de.md)
- [Fall 206 · BASECLS · Verschachtelte Menüboxen](fall206/README.de.md)
- [Fall 207 · BASECLS · Mausklicks und Ereigniswarteschlange](fall207/README.de.md)
- [Fall 208 · BASECLS · Gemeinsame DBF in zwei Sitzungen](fall208/README.de.md)
- [Fall 209 · DBFNDX · Sortierung und Suche](fall209/README.de.md)
- [Fall 210 · DBFNDX · Änderungen, Reindexierung und Memos](fall210/README.de.md)
- [Fall 211 · DBFMDX · Produktionstags, Sortierung und Suche](fall211/README.de.md)
- [Fall 212 · DBFMDX · Änderungen, Tagpflege und Memos](fall212/README.de.md)
- [Fall 213 · DBFMEMO · FPT und DBV anlegen und lesen](fall213/README.de.md)
- [Fall 214 · DBFMEMO · Memos und Indexschlüssel ändern](fall214/README.de.md)
- [Fall 215 · DBFBLOB · Binärdaten in indizierten Memo-Feldern](fall215/README.de.md)
- [Fall 216 · DBFBLOB · Eigenständiger FlexFile-Speicher](fall216/README.de.md)
- [Fall 217 · DBXStore · Typisierte Werte und Binärdaten](fall217/README.de.md)
- [Fall 218 · DBXStore · Änderungen und Verzeichnisblöcke](fall218/README.de.md)
- [Fall 219 · EXTEND · Zeit, Zeichenketten, Memos und Lesetasten](fall219/README.de.md)
- [Fall 220 · CLIPPER · Arrays, DBF-Metadaten und Datensatzsperren](fall220/README.de.md)
- [Fall 221 · EXTEND · Verzeichnis-Arrays und DOS-Pfade](fall221/README.de.md)
- [Fall 222 · CA-Clipper · Memo-Positionen](fall222/README.de.md)
- [Fall 223 · EXTEND · Verzeichnisse und Laufwerke](fall223/README.de.md)
- [Fall 224 · EXTEND · Farbpaare und Standardpaletten](fall224/README.de.md)
- [Fall 225 · CLIPPER · Tabellen-, Feld- und Datensatzinformationen](fall225/README.de.md)
- [Fall 226 · CLIPPER · Relationen und Zielbereiche](fall226/README.de.md)
- [Fall 227 · CLIPPER · Ordnungsinformationen für NTX und CDX](fall227/README.de.md)
- [Fall 228 · CLIPPER · Startreihenfolge und Filter der RDDs](fall228/README.de.md)
- [Fall 229 · CLIPPER · Explizite RDD-Registrierung](fall229/README.de.md)
- [Fälle 230, 232 und 233 · CLIPPER · Programmabbruch bei RDD-Registrierungsfehlern](fall230/README.de.md)
- [Fall 231 · CLIPPER · Implizite Registrierung eines Transfertreibers](fall231/README.de.md)
- [Fall 234 · CLIPPER · Indexhandles und Pfade](fall234/README.de.md)
- [Fall 235 · CLIPPER · CDX-Schlüssel, Reihenfolge und Scopes](fall235/README.de.md)
- [Fall 236 · CLIPPER · Benutzerdefinierte CDX-Ordnungen](fall236/README.de.md)
- [Fall 237 · CLIPPER · Ordnungsinformationen bei NDX und MDX](fall237/README.de.md)
- [Fall 238 · CLIPPER · CDX-Ordnungsfunktionen](fall238/README.de.md)
- [Fall 239 · CLIPPER · CDX-Ordnungen erstellen und pflegen](fall239/README.de.md)
- [Fall 240 · CLIPPER · CDX-Relationen mit Scope](fall240/README.de.md)
- [Fall 241 · CLIPPER · Vorgabetreiber und bedingte NTX-Indizes](fall241/README.de.md)
- [Fall 242 · CLIPPER · NTX-Teilindizes und DBF-Basistreiber](fall242/README.de.md)
- [Fall 243 · CLIPPER · Blöcke für Felder und Speichervariablen](fall243/README.de.md)
- [Fall 244 · CLIPPER · Symbole und Arbeitsbereiche bei Feldblöcken](fall244/README.de.md)
- [Fall 245 · CLIPPER · Anzeigepuffer und Palettenfunktionen](fall245/README.de.md)
- [Fall 246 · CLIPPER · Standardausgabe und Diagnosekanal](fall246/README.de.md)
- [Fall 247 · CLIPPER · Bildschirm- und Druckerausgabe](fall247/README.de.md)
- [Fall 248 · CLIPPER · Alert-Dialog und Tastenauswahl](fall248/README.de.md)
- [Fall 249 · CLIPPER · Bildschirmausgabe und Monitorzustand](fall249/README.de.md)
- [Fall 250 · CLIPPER · Tastaturpuffer und NextKey](fall250/README.de.md)
- [Fall 251 · CLIPPER · Abfrage von BIOS-Tastatureingaben](fall251/README.de.md)
- [ObjectDB · DOS-Referenz](objectdb/README.de.md)

## Originalbeispiele der Tools

```sh
python3 referenz/originalbeispiel.py
```

Der Runner verwendet die lokal installierten Originalquellen und kontrolliert ihre SHA-256-Werte. `BIORTHM.PRG` erhält den 1. Januar 1980 als Eingabe. Der Runner erfasst das DOS-Systemdatum und verwendet denselben Wert in plypper. `FILECNT.PRG` zählt vier vorbereitete Dateien und die Verzeichniseinträge einer separaten Testmappe. Der DOS-Lauf schreibt den VGA-Textspeicher nach Programmende als `VIDEO.BIN`. Die Abnahme vergleicht die ersten sieben Zeilen mit plypper, einschließlich Farbe und Leerzellen. Die Originalquellen verbleiben in der lokalen Tools-Installation.

`FTOKEN.PRG` wird als separates Modul an ein [Testprogramm](beispiele/ftoken/CHECK.PRG) gebunden. Dieses prüft 2.002 Tokens, insbesondere einen Token über die 10.000-Byte-Puffergrenze hinweg, und den Rückgabewert für eine fehlende Datei. plypper liefert für `MEMORY(1)` einen Kompatibilitätswert von 64 KiB. Die Beispielroutine begrenzt ihren Leseumfang selbst auf 10.000 Bytes.

## Lokale DOS-Werkzeuge einrichten

Für frische Referenzläufe die Originalmedien und Werkzeuge separat bereitstellen. Die Runner erwarten die installierten Dateien unter `referenz/dos/.lokal/`. Git ignoriert den Ordner samt den erzeugten Protokollen und DOS-Dateien.

### DOSBox-X und CA-Clipper 5.3

1. DOSBox-X installieren und bei den Runnern mit `--emulator <Pfad>` angeben oder die Umgebungsvariable `DOSBOX_X` setzen. Bei einer portablen Installation verwendet der Runner standardmäßig unter Windows `referenz/dos/.lokal/emulator/bin/x64/Release/dosbox-x.exe` und auf macOS `referenz/dos/.lokal/emulator/dosbox-x-sdl2/dosbox-x.app/Contents/MacOS/dosbox-x`. [DOSBox-X-Releases](https://github.com/joncampbell123/dosbox-x/releases)
2. CA-Clipper 5.3 Intl. mit Blinker nach `referenz/dos/.lokal/c/CLIP53` installieren. Die Runner erwarten Compiler und Linker in `BIN`, Bibliotheken in `LIB` und Header in `INCLUDE`. Alternativ kann Deark die benötigten Dateien aus den Verzeichnissen `DISK5` und `DISK6` lokal entpacken. [Deark](https://entropymine.com/deark/)

```sh
python referenz/dos/entpacken.py --clipper-only --clipper-media "/pfad/zu/Clipper-Medien" --deark "/pfad/zu/deark"
python referenz/programm.py --dos fall39
```

Fall 39 verwendet nur den Compiler, den Linker und die mit CA-Clipper gelieferten Bibliotheken. Für Fall 01 und die Tools-Referenzen kommt Clipper Tools 3 hinzu.

### Clipper Tools 3

Die Tools nach `referenz/dos/.lokal/c/CATOOLS` installieren. Wenn ein lokales Diskettenabbild vorliegt, kann es zusammen mit den Clipper-Medien für den DOS-Lauf vorbereitet werden.

```sh
python referenz/dos/entpacken.py --clipper-media "/pfad/zu/Clipper-Medien" --tools-image "/pfad/zu/TOOLS3.IMG" --deark "/pfad/zu/deark"
```

Die Arbeitskopie `referenz/dos/.lokal/install/TOOLS3.IMG` in DOSBox-X als Laufwerk `A:` einhängen und `INSTALL` starten. Dabei `referenz/dos/.lokal/c` schreibbar als `C:` einhängen, `C:\CATOOLS` als Ziel auswählen und die vier Installationsgruppen aktiv lassen. Die Runner setzen ihre Umgebung über die Batchdateien und binden die Installation bei Referenzläufen schreibgeschützt ein. [Prüfsummen des Referenzprofils](SHA256SUMS)

### Tools 3.0b für Clipper 5.3

Für die Fälle mit `CT53.LIB` den lokal bereitgestellten Tools-3.0b-Patch anwenden.

```sh
python referenz/dos/patch_tools.py "/pfad/zu/patch30b.zip"
python referenz/programm.py --dos fall44
```

Die Fälle 78, 136 und 137 verwenden außerdem den Real-Mode-Treiber `CTUS.OBJ` aus `53OBJ.LIF`. Den Treiber nach `referenz/dos/.lokal/c/CATOOLS/LIB/CTUS.OBJ` kopieren oder dessen Pfad über `CT53_WINDOW_DRIVER` setzen.

### Class(y) und Blinker 6

Für die Class(y)-Fälle erwartet der Runner Class(y) 2.4b unter `referenz/dos/.lokal/classy-2.4b` mit `INCLUDE/CLASS(Y).CH`, `OBJ/_CYCLASS.OBJ` und `LIB/CLASSY.LIB`. Blinker 6 liegt standardmäßig in `referenz/dos/.lokal/blinker6` mit `Bin/BLINKER.EXE`, `Bin/BLINKER.DLL` und `Lib/BLXCLP53.LIB`. Mit den Umgebungsvariablen `CLASSY_ROOT` und `BLINKER6_ROOT` lassen sich diese Installationspfade ändern.

```sh
python referenz/programm.py --dos fall60
python referenz/classy_beispiel.py --archive "/pfad/zu/class24b.zip"
```

Der zweite Befehl verwendet das unveränderte Beispiel aus dem lokalen Class(y)-Archiv. Ohne `--archive` sucht der Runner unter `referenz/dos/.lokal/class24b.zip`. [HERITEST-Referenz](fall82/README.de.md)

Der optionale Referenzlauf für Build und Fehlersprung in Multi-Edit benötigt zusätzlich die lokalen Archive `MEPROG.ZIP` und `MEMISC.ZIP` aus Multi-Edit 7.00j im selben Verzeichnis.

```sh
python referenz/multiedit.py --multiedit "/pfad/zu/multiedit" --classy-archive "/pfad/zu/class24b.zip"
```

Der Test prüft den erfolgreichen Build, den Sprung zu den beiden absichtlich fehlerhaften Zeilen und den Erhalt der letzten erfolgreich erzeugten Programme. Die [Testprojektdatei](multiedit/plypper.project.json) bezieht sich auf den temporären Ordner des Referenzlaufs.
