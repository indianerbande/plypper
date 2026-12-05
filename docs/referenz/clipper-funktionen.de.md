# CA-Clipper 5.3 – Funktionsreferenz

[English](clipper-funktionen.md)

Die Signaturen zeigen die in Plypper verfügbaren Aufrufe im dokumentierten Profil. Funktionen für Datenbanken beziehen sich ohne Alias auf den aktuellen Arbeitsbereich. Zahlen für Datensätze, Arrayelemente und Zeichenpositionen beginnen in der Regel bei 1. Textkoordinaten beginnen bei 0. [Befehle](clipper-befehle.de.md) · [Clipper Tools](clipper-tools.de.md)

## Arrays und Codeblöcke

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `ARRAY(nGroesse [, nGroesse, …])` | Neues Array mit `NIL`-Elementen, gegebenenfalls über mehrere Dimensionen. |
| `AADD(aArray, xWert)` | Hängt den Wert an und liefert ihn zurück. |
| `ACLONE(aArray)` | Kopiert ein Array einschließlich untergeordneter Arrays. |
| `ACOPY(aQuelle, aZiel [, nStart [, nAnzahl [, nZielStart]]])` | Kopiert Elemente im angegebenen Bereich und liefert das Zielarray. Enthaltene Arrays behalten ihre Referenzen. |
| `ADEL(aArray [, nPosition])` | Entfernt die Belegung, rückt spätere Elemente nach links und füllt den letzten Platz mit `NIL`. Die Arraylänge bleibt erhalten. |
| `AINS(aArray [, nPosition])` | Fügt an der Position `NIL` ein, verschiebt den Rest nach rechts und verliert das letzte Element. |
| `AFILL(aArray, xWert [, nStart [, nAnzahl]])` | Belegt Elemente und liefert das Array. |
| `ASIZE(aArray, nLaenge)` | Kürzt oder erweitert das Array. Neue Elemente sind `NIL`. |
| `ASCAN(aArray, xWertOderBlock [, nStart [, nAnzahl]])` | Liefert die erste passende Position oder 0. Ein Block gibt für einen Treffer `.T.` zurück. |
| `AEVAL(aArray, bAktion [, nStart [, nAnzahl]])` | Ruft den Block mit Element und seiner Position auf. Liefert das Array. |
| `ASORT(aArray [, nStart [, nAnzahl [, bKleiner]]])` | Sortiert das Array am Ort. Der Vergleichsblock entscheidet, ob sein erstes Argument vor dem zweiten einsortiert wird. |
| `EVAL(bBlock [, Argumente])` | Führt den Codeblock aus und liefert seinen Rückgabewert. |

[Arrayreferenzfälle](../../referenz/dos/fall16) · [Codeblöcke](../../referenz/dos/fall21)

## Zeichenketten und Bilder

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `LEN(cTextOderArray)` | Zeichenanzahl oder Arraylänge. |
| `ASC(cText)`, `CHR(nByte)` | Lesen den CP437-Wert des ersten Zeichens bzw. erzeugen das Zeichen eines Bytes. |
| `LEFT(cText, nAnzahl)`, `RIGHT(cText, nAnzahl)` | Liefern bis zu dieser Anzahl Zeichen vom linken bzw. rechten Rand. |
| `SUBSTR(cText, nStart [, nAnzahl])` | Liefert den Ausschnitt ab der angegebenen Position. Ohne Anzahl läuft er bis zum Ende. Negative Positionen beziehen sich auf das Ende. |
| `AT(cSuche, cText)` | Position der ersten Fundstelle oder 0. |
| `STRTRAN(cText, cSuche [, cErsatz [, nStartTreffer [, nAnzahl]]])` | Ersetzt Fundstellen, optional erst ab einem bestimmten Treffer und mit Begrenzung der Anzahl. |
| `ALLTRIM(cText)`, `LTRIM(cText)`, `RTRIM(cText)` | Entfernen Leerzeichen beidseitig, links bzw. rechts. |
| `LOWER(cText)`, `UPPER(cText)` | Ändern die Groß- und Kleinschreibung im unterstützten Zeichenprofil. |
| `REPLICATE(cText, nAnzahl)`, `SPACE(nAnzahl)` | Wiederholen eine Zeichenkette oder erzeugen eine Folge von Leerzeichen. |
| `TRANSFORM(xWert, cMaske)` | Formatiert den Wert nach der Clipper-Picture-Maske. Die dokumentierten Formen sind auch in `SAY` und `GET` nutzbar. |
| `EMPTY(xWert)` | Prüft typabhängig auf leeren Text, 0, falsche Logik, leeres Datum oder einen anderen leeren Wert. |

[Textfunktionen](../../referenz/dos/fall06) · [Zahlenformate](../../referenz/dos/fall31)

## Zahlen, Datum und Zeit

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `ABS(nWert)`, `INT(nWert)` | Betrag bzw. Ganzzahl durch Abschneiden der Nachkommastellen. |
| `MIN(xLinks, xRechts)`, `MAX(xLinks, xRechts)` | Liefern den kleineren bzw. größeren vergleichbaren Wert. |
| `ROUND(nWert, nStellen)` | Rundet auf die angegebene Dezimalstelle. |
| `STR(nWert [, nBreite [, nStellen]])`, `STRZERO(nWert [, nBreite [, nStellen]])` | Liefern einen numerischen Text mit Leerzeichen bzw. Nullen als Auffüllung. Bei Überlauf enthält das Ergebnis Sternchen. |
| `VAL(cText)` | Liest einen führenden numerischen Wert aus einer Zeichenkette. |
| `I2BIN(nWert)`, `L2BIN(nWert)` | Kodieren eine Ganzzahl als zwei bzw. vier Little-Endian-Bytes. |
| `BIN2I(cBytes)`, `BIN2L(cBytes)`, `BIN2W(cBytes)` | Dekodieren zwei Bytes vorzeichenbehaftet, vier Bytes vorzeichenbehaftet bzw. zwei Bytes ohne Vorzeichen. |
| `DATE()`, `TIME()`, `SECONDS()` | Liefern Hostdatum, Uhrzeit als `hh:mm:ss` bzw. Sekunden seit Mitternacht. |
| `CTOD(cDatum)`, `DTOC(dDatum)` | Konvertieren mit dem aktuellen Datumsformat zwischen Text und Datum. |
| `DTOS(dDatum)` | Gibt das Datum in der für Sortierung geeigneten Form `JJJJMMTT` zurück. |
| `DAY(dDatum)`, `MONTH(dDatum)`, `YEAR(dDatum)` | Geben Tag, Monat oder Jahr als Zahl zurück. |
| `DOW(dDatum)`, `CDOW(dDatum)`, `CMONTH(dDatum)` | Geben die Wochentagsnummer ab Sonntag gleich 1, den Wochentagsnamen oder den Monatsnamen zurück. |

## Dateien und Umgebung

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `FILE(cDatei)` | Prüft, ob die Datei über die unterstützten Suchpfade gefunden wird. |
| `DIRECTORY([cMaske [, cAttribute]])` | Liefert ein Array mit Name, Größe, Datum, Uhrzeit und Attributen pro Treffer. [Konstanten](../../plypper/include/DIRECTRY.CH) |
| `FCREATE(cDatei [, nAttribut])`, `FOPEN(cDatei [, nModus])` | Geben ein Handle oder `-1` zurück. `FCREATE()` kürzt eine bereits vorhandene Datei. [Modi](../../plypper/include/FILEIO.CH) |
| `FREAD(nHandle, @cPuffer, nBytes)` | Liest in die Übergabevariable. Der Rückgabewert ist die tatsächlich gelesene Byteanzahl. |
| `FREADSTR(nHandle, nBytes)` | Liefert die gelesenen Zeichen aus der Datei. |
| `FWRITE(nHandle, cBytes [, nAnzahl])` | Schreibt Bytes und liefert die tatsächlich geschriebene Anzahl. |
| `FSEEK(nHandle, nOffset [, nBasis])` | Positioniert ab Dateianfang (0), aktueller Position (1) oder Dateiende (2). Liefert die neue Position oder `-1`. |
| `FCLOSE(nHandle)`, `FERROR()` | Schließen mit logischem Ergebnis bzw. fragen den letzten Datei-Fehlercode ab. |
| `FERASE(cDatei)`, `FRENAME(cAlt, cNeu)` | Löschen oder benennen um. Rückgabe ist 0 bei Erfolg und `-1` bei Fehler. |
| `MEMOREAD(cDatei)` | Liest eine Textdatei als Zeichenkette. |
| `DIRCHANGE(cOrdner)`, `DIRMAKE(cOrdner)`, `DIRREMOVE(cOrdner)` | Wechseln, erstellen oder entfernen ein Verzeichnis. |
| `DISKCHANGE([cLaufwerk])`, `DISKNAME()` | Wechseln bzw. lesen das Laufwerk im Hostprofil. |
| `CURDIR([cLaufwerk])` | Gibt das aktuelle Verzeichnis ohne Laufwerksbuchstaben und äußere Backslashes zurück. |
| `DISKSPACE([nLaufwerk])`, `ISDISK(cLaufwerk)` | Lesen den freien Speicher in Bytes oder prüfen, ob der Laufwerksbuchstabe vorhanden ist. |
| `MAKEDIR(cOrdner)` | Erstellt ein Verzeichnis und gibt 0 oder den DOS-Fehlercode zurück. |
| `GETENV(cName)` | Liest den Wert einer Host-Umgebungsvariablen oder liefert eine leere Zeichenkette. |

[Dateioperationen](../../referenz/dos/fall11) · [Verzeichnisse und Laufwerke](clipper-tools.de.md#dateien-und-verzeichnisse) · [EXTEND.LIB unter DOS](../../referenz/dos/fall223/README.de.md)

## Datenbanken, Felder und Sperren

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `DBCREATE(cDatei, aStruktur [, cTreiber])` | Legt eine DBF anhand von Feldbeschreibungen wie `{"PREIS", "N", 8, 2}` an. |
| `DBUSEAREA([lNeu [, cTreiber]], cDatei [, cAlias [, lShared [, lReadonly]]])` | Öffnet die DBF und bindet bei Bedarf einen Alias. |
| `DBSELECTAREA(xBereich)`, `SELECT([cAlias])`, `ALIAS([nBereich])` | Wechseln den Arbeitsbereich, liefern seine Nummer bzw. lesen den Alias. |
| `DBCLOSEAREA()`, `DBCLOSEALL()` | Schließen den aktuellen bzw. alle Arbeitsbereiche. |
| `DBAPPEND([lUnlock])`, `DBDELETE()`, `DBRECALL()` | Fügen einen leeren Datensatz hinzu, setzen eine Löschmarkierung oder nehmen sie zurück. |
| `DBCOMMIT()`, `DBCOMMITALL()` | Schreiben ausstehende Änderungen im aktuellen bzw. in allen Arbeitsbereichen. |
| `DBGOTOP()`, `DBGOBOTTOM()`, `DBGOTO(nSatz)`, `DBSKIP([nAnzahl])` | Positionieren am Anfang, Ende, bei einer physischen Datensatznummer oder relativ zur aktuellen Position. |
| `BOF()`, `EOF()`, `FOUND()`, `DELETED()` | Melden Anfangsgrenze, Endgrenze, Treffer der Suche und Löschmarkierung als logische Werte. |
| `RECNO()`, `LASTREC()`, `RECCOUNT()` | Liefern die aktuelle Datensatznummer bzw. die physische Datensatzanzahl. |
| `DBSTRUCT()` | Liefert ein Array von Feldbeschreibungen mit Name, Typ, Länge und Dezimalstellen. |
| `FCOUNT()`, `DBFIELDINFO(nTyp, nFeld)` | Geben die Feldanzahl bzw. Name, Typ, Länge oder Dezimalstellen eines Feldes zurück. |
| `DBINFO(nTyp)`, `DBRECORDINFO(nTyp [, nSatz])` | Fragen Tabellen- und Datensatzdaten ab, darunter Pufferstatus, Sperren und die Position im aktiven Index. [DBFNTX-Vergleich](../../referenz/dos/fall225/README.de.md) |
| `DBRELATION(nRelation)`, `DBRSELECT(nRelation)` | Liefern den Ausdruck bzw. die Nummer des Zielarbeitsbereichs einer Relation. [DOS-Vergleich](../../referenz/dos/fall226/README.de.md) |
| `FIELDNAME(nFeld)`, `FIELDPOS(cName)` | Lesen den Feldnamen bzw. die einsbasierte Feldposition. |
| `FIELDGET(nFeld)`, `FIELDPUT(nFeld, xWert)` | Lesen bzw. schreiben das Feld des aktuellen Datensatzes. |
| `FIELDBLOCK(cFeld)`, `FIELDWBLOCK(cFeld, nBereich)`, `MEMVARBLOCK(cVariable)` | Liefert Lese- und Schreibblöcke für Felder oder Speichervariablen. [DOS-Vergleich](../../referenz/dos/fall243/README.de.md) |
| `DBSETFILTER(bBedingung [, cText])`, `DBCLEARFILTER()`, `DBFILTER()` | Setzen bzw. löschen den Filter oder geben dessen gespeicherten Ausdruckstext zurück. |
| `DBSETRELATION(xZiel, bSchluessel [, cText [, lAdditive]])`, `DBCLEARRELATION()` | Verknüpfen die Navigation mit einem Zielarbeitsbereich oder löschen die Relationen. |
| `DBEVAL(bAktion [, bFor [, bWhile [, nNext [, nRecord [, lRest]]]]])` | Führt die Aktion für die Datensätze des angegebenen Bereichs aus. |
| `RLOCK()`, `DBRLOCK([nSatz])`, `FLOCK()` | Versuchen eine Datensatzsperre, eine gezielte Datensatzsperre bzw. eine Tabellensperre. Prüfe das logische Ergebnis vor Änderungen im gemeinsamen Betrieb. |
| `DBUNLOCK()`, `DBUNLOCKALL()` | Geben die Sperren des aktuellen bzw. aller Arbeitsbereiche frei. |
| `RDDNAME()`, `RDDSETDEFAULT([cTreiber])` | Liefern den Treiber des Arbeitsbereichs oder lesen bzw. setzen den Standardtreiber. |
| `RDDLIST([nTyp])` | Liefert die sichtbaren registrierten Treiber als Array. [DOS-Vergleich](../../referenz/dos/fall228/README.de.md) |
| `RDDREGISTER(cName [, nTyp])` | Registriert einen verfügbaren Treiber und liefert `NIL`. [DOS-Vergleich](../../referenz/dos/fall229/README.de.md) |
| `DBSETDRIVER([cTreiber])`, `DBFONLY()` | Lesen oder setzen den Vorgabetreiber bzw. binden den DBF-Basistreiber ein. [DOS-Vergleich](../../referenz/dos/fall242/README.de.md) |
| `DBEDIT([nOben, nLinks, nUnten, nRechts, aSpalten, cBenutzerfunktion, …])` | Zeigt die DBF in einem Text-Browse. Spalten können Ausdrücke, Masken sowie Kopf- und Fußzeilen verwenden. [Parameter und Rückgaben im Testprofil](../../referenz/dos/fall91/README.de.md) |

[DBF-How-to](../howtos/clipper-dbf.de.md) · [DBF-Formate und Sperren](../formate.de.md#dbf-indizes-und-memos) · [DBEVAL-Auswahl](../../referenz/dos/fall111)

## Indizes

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `DBCREATEINDEX(cDatei, cAusdruck [, bSchluessel [, lUnique]])` | Baut einen NTX-Index mit dem angegebenen Schlüsselausdruck auf. |
| `DBSETINDEX(cDatei)`, `DBCLEARINDEX()` | Öffnen einen Index bzw. schließen die offenen Indizes. |
| `DBSETORDER(nIndex)`, `INDEXORD()` | Wählen den aktiven Index oder fragen dessen Nummer ab. |
| `INDEXKEY([nIndex])`, `ORDNAME([nIndex])` | Liefern den gespeicherten Schlüsselausdruck bzw. den Namen der Ordnung. |
| `DBREINDEX()` | Baut die geöffneten Indizes neu. |
| `DBSEEK(xSchluessel [, lSoft [, lLast]])` | Sucht im aktiven Index und liefert den Trefferstatus. Mit `lLast` wird der letzte gleiche Schlüssel gesucht. |
| `ORDSCOPE(nSeite [, xGrenze])` | Liest oder setzt die Schlüsselgrenze. Seite 0 steht für oben, Seite 1 für unten. `NIL` als zweites Argument löscht die Grenze. |
| `DBORDERINFO(nTyp [, cDatei [, xOrdnung [, xWert]]])` | Liest Ordnungsdaten und kann unterstützte Einstellungen wie CDX-Scopes und Sortierrichtung ändern. [NTX- und CDX-Vergleich](../../referenz/dos/fall227/README.de.md) · [Erweiterte CDX-Abfragen und Einstellungen](../../referenz/dos/fall235/README.de.md) |
| `ORDDESCEND([xTag [, cDatei [, lAbsteigend]]])` | Fragt die Sortierrichtung ab und kann sie bei CDX für einen gewählten Tag ändern. [DOS-Vergleich](../../referenz/dos/fall242/README.de.md) |
| `ORDDESTROY(cTag [, cDatei])` | Entfernt einen CDX-Tag. |
| `ORDBAGEXT()`, `ORDBAGNAME()`, `ORDFOR()`, `ORDISUNIQUE()`, `ORDSETFOCUS()` | Fragen Index und Ordnung ab oder wählen die aktive Ordnung. [DOS-Vergleich](../../referenz/dos/fall238/README.de.md) |
| `ORDLISTADD()`, `ORDLISTCLEAR()`, `ORDLISTREBUILD()` | Hängen Ordnungen an, schließen sie oder bauen sie neu auf. [DOS-Vergleich](../../referenz/dos/fall239/README.de.md) |
| `ORDCONDSET()`, `ORDCREATE()` | Bereiten Bedingungen und Satzbereich vor und erstellen die Ordnung. [NTX-Vergleich](../../referenz/dos/fall241/README.de.md) · [CDX-Vergleich](../../referenz/dos/fall239/README.de.md) |
| `ORDKEYCOUNT()`, `ORDKEYNO()`, `ORDKEYVAL()`, `ORDKEYGOTO()`, `ORDSKIPUNIQUE()` | Fragen Schlüssel ab oder navigieren in der Ordnung. [DOS-Vergleich](../../referenz/dos/fall238/README.de.md) |
| `ORDKEYADD()`, `ORDKEYDEL()` | Fügen Schlüssel in benutzerdefinierten CDX-Ordnungen hinzu oder entfernen sie. [DOS-Vergleich](../../referenz/dos/fall239/README.de.md) |
| `ORDSETRELATION(xBereich, bSchlüssel [, cAusdruck])` | Verknüpft zwei Arbeitsbereiche und setzt den Scope am Kind-Tag. [DOS-Vergleich](../../referenz/dos/fall240/README.de.md) |

[Indizes und Suchreihenfolge](clipper-befehle.de.md#indizes-und-suchreihenfolge)

## Bildschirm und Eingabe

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `ROW()`, `COL()`, `MAXROW()`, `MAXCOL()` | Position des Cursors bzw. höchste gültige Zeilen- und Spaltennummer. |
| `QOUT([Werte])`, `QQOUT([Werte])` | Schreiben Werte mit bzw. ohne vorherigen Zeilenumbruch. |
| `OUTSTD([Werte])`, `OUTERR([Werte])` | Schreiben ohne zusätzlichen Zeilenumbruch auf die Standardausgabe bzw. den Diagnosekanal. [DOS-Vergleich](../../referenz/dos/fall246/README.de.md) |
| `SETPOS(nZeile, nSpalte)`, `DEVPOS(nZeile, nSpalte)`, `SETPRC(nZeile, nSpalte)` | Positionieren den Cursor auf Textschirm, gewähltem Gerät bzw. in der Druckausgabe. [DOS-Vergleich für DEVPOS](../../referenz/dos/fall247/README.de.md) |
| `DEVOUT(xWert [, cFarbe])`, `DEVOUTPICT(xWert, cPicture [, cFarbe])` | Schreiben einen Wert an der Cursorposition auf das aktive Gerät. `DEVOUTPICT()` formatiert ihn gemäß Picture. [DOS-Vergleich](../../referenz/dos/fall247/README.de.md) |
| `DISPOUT(xWert [, cFarbe])`, `DISPOUTAT(nZeile, nSpalte, xWert [, cFarbe])` | Schreiben an der aktuellen bzw. angegebenen Cursorposition direkt auf den Bildschirm. [DOS-Vergleich](../../referenz/dos/fall249/README.de.md) |
| `ISCOLOR()`, `NOSNOW([lAktiv])` | Prüfen den Farbmodus bzw. lesen oder ändern den Schalter für die CGA-Schneeunterdrückung. [DOS-Vergleich](../../referenz/dos/fall249/README.de.md) |
| `PROW()`, `PCOL()` | Geben die aktuelle Druckerzeile und -spalte zurück. Die Spalte enthält den Druckrand. [DOS-Vergleich](../../referenz/dos/fall247/README.de.md) |
| `ALERT(cMeldung [, aOptionen [, cFarbe]])` | Zeigt einen Textdialog und gibt die bei 1 beginnende Optionsnummer zurück. Esc ergibt 0. Für leere Meldungen oder Werte ohne Zeichentyp lautet die Rückgabe `NIL`. [DOS-Vergleich](../../referenz/dos/fall248/README.de.md) |
| `SETMODE(nZeilen, nSpalten)`, `GMODE([nModus])` | Setzen das Textformat bzw. lesen oder wechseln den logischen Videomodus im Hostprofil. |
| `SETCOLOR([cFarbe])`, `SETCURSOR([nForm])` | Lesen die bisherige Farbe bzw. Cursorform und setzen bei Übergabe den neuen Wert. |
| `COLORSELECT(nIndex)`, `ISDEFCOLOR()`, `SETBLINK([lBlinken])` | Wählen einen Farbeintrag, prüfen die Startpalette und schalten zwischen Blinken und heller Hintergrundfarbe um. [DOS-Vergleich](../../referenz/dos/fall245/README.de.md) |
| `DISPBEGIN()`, `DISPCOUNT()`, `DISPEND()` | Puffern Anzeigeaktualisierungen und verwalten die Verschachtelung. [DOS-Vergleich](../../referenz/dos/fall245/README.de.md) |
| `DISPBOX(nOben, nLinks, nUnten, nRechts, xRahmen [, cFarbe])` | Zeichnet einen Rahmen. `xRahmen` kann eine der eingebauten Rahmenarten oder eine Folge von Rahmenzeichen sein. |
| `SCROLL(nOben, nLinks, nUnten, nRechts [, nZeilen [, nSpalten]])` | Verschiebt Inhalte im Rechteck oder leert es mit den Verschiebungen 0. |
| `SAVESCREEN([nOben, nLinks, nUnten, nRechts])`, `RESTSCREEN(nOben, nLinks, nUnten, nRechts, cBild)` | Sichern und restaurieren Zeichen mit VGA-Attributen. |
| `INKEY()`, `INKEY(0 [, nMaske])`, `LASTKEY()` | Lesen den Tastencode bzw. den zuletzt gelesenen Code. `INKEY(0)` wartet auf Eingabe. Positive Wartezeiten sind offen. |
| `NEXTKEY()` | Liest den vorgemerkten Tastencode ohne ihn zu entnehmen oder `LASTKEY()` zu ändern. [DOS-Vergleich](../../referenz/dos/fall250/README.de.md) · [DOS-Eingabe](../../referenz/dos/fall251/README.de.md) |
| `SETKEY(nTaste [, bAktion])` | Liest bzw. ändert die Zuordnung eines Tastencodes. `NIL` als zweites Argument löscht sie. |
| `READINSERT([lAktiv])`, `READKILL([lAktiv])`, `UPDATED()` | Lesen bzw. ändern Einfüge- und Abbruchzustand, oder melden eine Änderung aus dem zuletzt verarbeiteten Formular. |
| `ACHOICE(nOben, nLinks, nUnten, nRechts, aTexte [, xAuswahl [, cFunktion, …]])` | Gibt die einsbasierte Auswahl in einer Textliste zurück. Ohne Benutzerfunktion liefert Esc 0. [Callback-Profil](../../referenz/dos/fall88/README.de.md) |
| `MEMOEDIT(cText [, nOben, nLinks, nUnten, nRechts, lEdit, …])` | Öffnet den Texteditor. Strg+W liefert den übernommenen, Esc den ursprünglichen Text. [Parameter und Callback](../../referenz/dos/fall92/README.de.md) |
| `TBROWSEDB(nOben, nLinks, nUnten, nRechts)`, `TBCOLUMNNEW(cTitel, bWert)` | Erzeugen einen DBF-Browse und eine Spaltenbeschreibung mit einem Block zur Wertabfrage. |

[Textoberfläche und unterstützte Raster](../textbildschirm.de.md)

## Programmzustand und Fehler

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `BREAK([xWert])` | Verlässt die laufende Sequenz und übergibt den Wert an `RECOVER USING`. |
| `ERRORBLOCK([bNeu])` | Liefert den bisher installierten Fehlerblock und setzt bei Übergabe einen neuen. |
| `ERRORNEW()` | Erzeugt ein Clipper-Fehlerobjekt. |
| `ERRORLEVEL([nStatus])` | Liest den aktuellen Prozessstatus und setzt ihn bei Übergabe. |
| `IF(lBedingung, xDann, xSonst)`, `IIF(lBedingung, xDann, xSonst)` | Liefern den Wert des gewählten Zweigs. Der Compiler wertet nur diesen Zweig aus. |
| `MEMORY([nModus])` | Liefert einen Laufzeitwert zum Speicherprofil. Die Ergebnisse beziehen sich auf Plypper. |
| `PCOUNT()` | Liefert die Zahl der übergebenen Argumente der laufenden Routine. |
| `SET(nOption [, xWert])` | Liest und ändert unterstützte Laufzeitoptionen. Der Header enthält ihre Konstanten. [SET.CH](../../plypper/include/SET.CH) |
| `SETCANCEL([lAktiv])` | Fragt den Zustand des Programmabbruchs per Tastatur ab oder setzt ihn. |
| `TYPE(cAusdruck)`, `VALTYPE(xWert)` | Liefern einen Typbuchstaben aus einem Ausdruckstext bzw. aus einem bereits ausgewerteten Wert. `NIL` ergibt `U`. |
| `VERSION()` | Liefert die Versionskennung der Laufzeit. |

[Fehlerbehandlung und Ersatzwerte](../../referenz/dos/fall49/README.de.md) · [Laufzeitregister](../../plypper/runtime.py)
