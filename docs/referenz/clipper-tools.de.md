# Clipper Tools 3 – Befehle und Funktionen

[English](clipper-tools.md)

Plypper stellt Tools-Funktionen direkt in der Runtime bereit. Zahlen, Zeichenketten und Bildschirminhalte orientieren sich in den geprüften Profilen an der CP437-Darstellung von Clipper. Aufrufe für Laufwerke und Systeminformationen bilden den Host ab. [How-to zur Textaufbereitung](../howtos/tools-text.de.md)

[Zeichen](#zeichen-und-byteoperationen) · [Suche](#suche-und-token) · [Zahlen](#zahlen-bits-und-konvertierung) · [Kalender](#datum-zeit-und-mathematik) · [Dateien](#dateien-und-verzeichnisse) · [Laufwerke](#system-und-laufwerke) · [Bildschirm](#textbildschirm-und-fenster) · [Eingabe](#eingabe-und-laufzeitoptionen)

## Befehlsformen aus CT.CH

| Clipper-Form | Umfang in Plypper |
| --- | --- |
| `USE … INDEX …` | Öffnet die angegebenen Indizes und berücksichtigt `CSETRDONLY()` für den Schreibschutz. |
| `SET KEY … TO …`, `SET FUNCTION … TO …` | Speichert die Zuordnung für `CSETKEY()` bzw. den Text für `CSETFUNC()`. |
| `SET TYPEAHEAD TO …` | Setzt die Puffergröße und leert die Tools-Tastenhistorie. |
| `SAVESETKEY()`, `RESTSETKEY()`, `SETCURSOR()` | Sichern und laden die Zuordnungen mit ihren Prozedurnamen bzw. setzen die Cursorform zurück. |

[Clipper-Befehle](clipper-befehle.de.md#bildschirm-tastatur-und-formulare) · [Eingabezustand im DOS-Vergleich](../../referenz/dos/fall64/README.de.md)

## Zeichen und Byteoperationen

In diesen Tabellen bezeichnet `nPos` eine einsbasierte Zeichenposition, sofern bei der Funktion nichts anderes angegeben ist. Die meisten Textfunktionen liefern den bearbeiteten Text zurück.

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `ADDASCII(cText, nWert [, nPos])` | Addiert zum Byte an der Position und verwendet die unteren acht Bits. Vorgabe ist die letzte Position. |
| `ASCPOS(cText [, nPos])`, `VALPOS(cText [, nPos])` | Liefern den CP437-Wert bzw. den numerischen Ziffernwert an der Position. |
| `CHARADD(cText, cMaske)`, `CHARAND(cText, cMaske)`, `CHAROR(cText, cMaske)`, `CHARXOR(cText, cMaske)` | Wenden Addition, UND, ODER bzw. XOR byteweise an. Eine kürzere Maske wiederholt sich. |
| `CHARNOT(cText)` | Invertiert alle Bits jedes Bytes. |
| `CHAREVEN(cText)`, `CHARODD(cText)` | Liefern die Zeichen an geraden bzw. ungeraden Positionen. |
| `CHARLIST(cText)`, `CHARNOLIST([cText])` | Liefern die im Text vorkommenden bzw. fehlenden Bytes ohne Wiederholung. |
| `CHARMIRR(cText [, lLeerzeichen])` | Spiegelt den Text. Bei `.T.` bleiben abschließende Leerzeichen am rechten Rand. |
| `CHARMIX(cText [, cAndere])` | Verwebt jedes Zeichen mit einem Zeichen aus der zweiten Folge. |
| `CHARONE(cText)`, `CHARONE(cMenge, cText)` | Verdichten benachbarte gleiche Zeichen. Die zweite Form beschränkt die Verdichtung auf Zeichen aus der ersten Folge. |
| `CHARONLY(cMenge, cText)`, `CHARREM(cMenge, cText)` | Behalten bzw. entfernen Zeichen aus der vorgegebenen Menge. |
| `CHARREPL(cSuche, cText, cErsatz [, lEinDurchgang])` | Ersetzt Suchzeichen entsprechend ihrer Position in der Ersatzfolge. |
| `CHARSORT(cText [, nBlock [, nVergleich [, nAuslassen [, nSchluesseloffset [, nLaenge [, lAbsteigend]]]]]])` | Sortiert CP437-Blöcke. Der Offset im Block beginnt bei 0. Der außen liegende Text bleibt erhalten. |
| `CHARSWAP(cText)` | Vertauscht die Zeichen jedes Zweierpaars. |
| `WORDONE(cText)`, `WORDONE(cMenge, cText)`, `WORDONLY(cMenge, cText)` | Verarbeiten Zweibytewörter. `WORDONE()` verdichtet benachbarte Wiederholungen und `WORDONLY()` behält nur die Wörter der Menge. |
| `WORDSWAP(cText [, lZeichenAuch])` | Vertauscht je zwei benachbarte Zweibytewörter. Bei `.T.` werden dabei auch ihre Zeichen vertauscht. |
| `WORDTOCHAR(cSuche, cText, cErsatz)`, `WORDREPL(cSuche, cText, cErsatz [, lBeliebigePosition])` | Ersetzen die gesuchten Zweibytewörter durch einzelne Zeichen bzw. Zweibytewörter. |
| `CHARRELA(cErstes, cText, cZweites, cAndererText)` | Findet die erste Position mit passenden Zeichenfolgen auf beiden Seiten. Liefert 0 ohne Treffer. |
| `CHARRELREP(cErstes, cText, cZweites, cAndererText, cErsatz)` | Ersetzt Text in der vierten Zeichenkette an den gemeinsam passenden Positionen. |
| `RANGEREM(xVon, xBis, cText)`, `RANGEREPL(xVon, xBis, cText, cErsatz)` | Entfernen bzw. ersetzen Zeichen aus dem inklusiven Bytebereich. Grenzwerte können Bytes oder Zeichen sein. |
| `PADLEFT(cText, nBreite [, xFuellung])`, `PADRIGHT(cText, nBreite [, xFuellung])` | Bringen Text durch links- bzw. rechtsseitiges Füllen oder Kürzen auf die Zielbreite. |
| `CENTER(cText [, nBreite [, xFuellung [, lBeidseitig]]])` | Zentriert Text. Bei `.T.` werden beide Ränder aufgefüllt. |
| `JUSTLEFT(cText [, xFuellung])`, `JUSTRIGHT(cText [, xFuellung])` | Verschieben die Randfüllung auf die andere Seite. Die Länge bleibt gleich. |
| `REMLEFT(cText [, xFuellung])`, `REMRIGHT(cText [, xFuellung])`, `REMALL(cText [, xFuellung])` | Entfernen Füllzeichen am linken, rechten oder an beiden Rändern. Standard ist Leerzeichen. |
| `COUNTLEFT(cText [, xFuellung])`, `COUNTRIGHT(cText [, xFuellung])` | Zählen Füllzeichen am linken bzw. rechten Rand. |
| `REPLLEFT(cText [, cErsatz [, xFuellung]])`, `REPLRIGHT(…)`, `REPLALL(…)` | Ersetzen Randfüllung links, rechts oder beidseitig. |
| `EXPAND(cText [, nZwischenraum [, xFuellung]])` | Fügt zwischen einzelnen Zeichen Füllzeichen ein. |
| `CHARSPREAD(cText, nBreite [, xFuellung])` | Verteilt zusätzliche Füllzeichen über vorhandene Zwischenräume. |
| `TABEXPAND(cText [, nBreite [, xFuellung]])`, `TABPACK(cText [, nBreite [, xFuellung]])` | Ersetzen Tabs durch Füllzeichen oder fassen Füllzeichen zu Tabs zusammen. Standard ist ein Raster von acht Spalten. |
| `POSCHAR(cText, cZeichen [, nPos])`, `POSREPL(cText, cErsatz [, nPos])` | Ersetzen ein Zeichen bzw. einen Ausschnitt. Standardposition ist am rechten Ende des betroffenen Ausschnitts. |
| `POSDEL(cText [, nPos [, nAnzahl]])`, `POSINS(cText, cTeil [, nPos])` | Löschen Zeichen oder fügen einen Text an der gewünschten Position ein. |
| `POSDIFF(cLinks, cRechts [, nAuslassen])`, `POSEQUAL(cLinks, cRechts [, nAnzahl [, nAuslassen]])` | Suchen die erste Abweichung bzw. den ersten ausreichend langen übereinstimmenden Abschnitt. Rückgabe ist die Position oder 0. |
| `POSALPHA(cText [, lInvertiert [, nAuslassen]])`, `POSLOWER(…)`, `POSUPPER(…)` | Suchen einen ASCII-Buchstaben der gewünschten Art. Bei `.T.` wird nach einem Nichttreffer gesucht. |
| `POSRANGE(xVon, xBis, cText [, lInvertiert [, nAuslassen]])` | Sucht innerhalb des Bytebereichs bzw. bei invertierter Suche außerhalb. |
| `CHARPACK(cText [, nMethode])`, `CHARUNPACK(cDaten)` | Packen bzw. entpacken CP437-Bytefolgen in den geprüften Tools-Formaten. |
| `CSETREF([lUnterdruecken])` | Liest oder setzt die Unterdrückung des Text-Rückgabewerts bei unterstützten Referenzaufrufen. Die Änderung der Referenz bleibt wirksam. |
| `STRSWAP(@cLinks, @cRechts)` | Tauscht die gleich langen führenden Teilstücke beider Variablen aus und liefert eine leere Zeichenkette. |

Unterstützte Referenzargumente sind unter anderem der Text bei `POSCHAR()`, `CHARSORT()`, `JUSTLEFT()`, `JUSTRIGHT()` und den drei `REPL…()`-Aufrufen. Bei `WORDREPL()` ist es das zweite, bei `CHARRELREP()` das vierte Argument. Beispiel mit vorherigem Zustand:

```clipper
LOCAL cCode := "A001", lAlt
lAlt := CSetRef(.T.)
PosChar(@cCode, "B", 1)
CSetRef(lAlt)
? cCode
```

[Zeichenoperationen](../../referenz/dos/fall06) · [Gepackte Bytefolgen](../../referenz/dos/fall45/README.de.md) · [Token und Referenzen](../../referenz/dos/fall56/README.de.md)

## Suche und Token

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `ATNUM(cSuche, cText [, nTreffer [, nAuslassen]])` | Gibt die Position eines Treffers zurück, ohne Treffer 0. Ohne Treffernummer wird der letzte Treffer gewählt. |
| `BEFORATNUM(cSuche, cText [, nTreffer [, nAuslassen]])`, `AFTERATNUM(…)` | Liefern den Teil vor bzw. nach dem gewählten Treffer. |
| `NUMAT(cSuche, cText [, nAuslassen])` | Zählt Fundstellen. |
| `ATADJUST(cSuche, cText, nZiel [, nTreffer [, nAuslassen [, xFuellung]]])` | Verschiebt eine Fundstelle auf die Zielposition, indem Auffüllung eingefügt oder entfernt wird. |
| `ATREPL(cSuche, cText, cErsatz [, nTreffer [, lNurDieser]])` | Ersetzt bis zur angegebenen Trefferzahl. Bei `lNurDieser` wird nur der ausgewählte Treffer ersetzt. |
| `CSETATMUPA([lUeberlappend])` | Liest oder setzt die überlappende Suche. |
| `SETATLIKE([nModus [, cPlatzhalter]])` | Liest oder setzt den Suchmodus. `1` aktiviert ein Ersatzzeichen für genau ein Zeichen. `0` sucht wörtlich. |
| `LIKE(cMuster, cText)` | Prüft einen Text gegen das Muster mit `*` und `?`. |
| `STRDIFF(cLinks, cRechts [, nErsetzen [, nLoeschen [, nEinfuegen]]])` | Berechnet die gewichtete Differenz zwischen zwei Texten. |
| `TOKEN(cText [, cTrenner [, nToken [, nSkip]]])` | Liefert das gewählte Teilstück oder leeren Text. Ohne Nummer wird das letzte Teilstück gewählt. |
| `ATTOKEN(cText [, cTrenner [, nToken [, nSkip]]])`, `NUMTOKEN(cText [, cTrenner [, nSkip]])` | Liefern die Startposition eines Tokens bzw. zählen die Tokens. |
| `TOKENLOWER(cText [, cTrenner [, nAnzahl [, nSkip]]])`, `TOKENUPPER(…)` | Ändern den Anfangsbuchstaben der ausgewählten Tokens. |
| `TOKENSEP([lDanach])` | Gibt das zuletzt bei `TOKEN()` beobachtete Trennzeichen vor bzw. bei `.T.` nach dem Token zurück. |
| `TOKENINIT(@cText [, cTrenner [, nSkip]])` | Startet einen Tokenlauf und vereinheitlicht die Trennzeichen im übergebenen Text. Liefert bei Initialisierung aus einer Textreferenz `.T.`. |
| `TOKENNEXT([cText])`, `TOKENEND()`, `TOKENAT([lEnde])` | Lesen das nächste Token, fragen das Ende ab bzw. geben Anfangs- oder Endposition zurück. |
| `SAVETOKEN()`, `RESTTOKEN(cZustand)` | Sichern und laden den Tokenzustand in derselben Runtime. Der Text aus `SAVETOKEN()` ist ein undurchsichtiger Zustandswert. |

[Textsuche und Ersetzen](../../referenz/dos/fall94/README.de.md) · [Zustände und Wiederaufnahme](../../referenz/dos/fall56/README.de.md)

## Zahlen, Bits und Konvertierung

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `CTON(cZahl [, nBasis])`, `NTOC(nZahl [, nBasis [, nBreite [, xFuellung]]])` | Lesen bzw. schreiben Ziffern zur angegebenen Basis von 2 bis 36. Standard ist 10. |
| `NUMAND(nA, nB [, nWeitere, …])`, `NUMOR(…)`, `NUMXOR(…)`, `NUMNOT(nA)` | Wenden bitweise Operationen an 16-Bit-Werten an. |
| `NUMLOW(nWert)`, `NUMHIGH(nWert)` | Liefern das niedrige bzw. hohe Byte. |
| `NUMROL(nWert, nSchritte [, lByte])`, `NUMMIRR(nWert [, lByte])` | Rotieren bzw. spiegeln Bits. Die Byteoption begrenzt die Operation auf das niedrige Byte. |
| `SETBIT(nWert, nPos [, nPos, …])`, `CLEARBIT(nWert, nPos [, nPos, …])`, `ISBIT(nWert, nPos)` | Setzen, löschen oder prüfen Bits. Position 1 bezeichnet das niederwertigste Bit. |
| `NUMCOUNT([nAenderung [, lSetzen]])` | Liefert den internen Zähler. Ein Argument addiert, mit `lSetzen` wird der Wert ersetzt. |
| `CTOBIT(cMenge, cAlphabet)`, `BITTOC(nBits [, cAlphabet [, lAusrichten]])` | Ordnen Zeichen den Bitpositionen des übergebenen Alphabets zu oder wandeln Bits wieder in Zeichen um. |
| `ASCIISUM(cText)`, `CHECKSUM(cText)` | Summieren CP437-Bytes bzw. erzeugen den Tools-Prüfwert. |
| `FTOC(nWert)`, `CTOF(cBytes)` | Kodieren oder lesen eine 64-Bit-Gleitkommazahl im Little-Endian-Format. |
| `HEXTOSTR(cBytes)`, `STRTOHEX(cHex)` | Schreiben pro CP437-Byte zwei Hexziffern bzw. wandeln Hexpaare in Bytes um. |
| `LTOC(lWert)`, `LTON(lWert)` | Geben `"T"`/`"F"` bzw. 1/0 zurück. |
| `XTOC(xWert)` | Kodiert Werte typabhängig. Zahlen werden binär, Datumswerte in DBF-Textform kodiert. |
| `BLANK(xWert [, lLaengeErhalten])`, `COMPLEMENT(xWert)` | Bilden den typabhängigen leeren bzw. komplementären Wert. Zeichenketten werden bei `COMPLEMENT()` byteweise invertiert. |
| `NUL([Wert, …])` | Gibt eine leere Zeichenkette zurück. |

Mit `PLYPPER_CT_LIBRARY=CT53` gelten die Funktionsnamen der gepatchten `CT53.LIB`. Dann kodiert `STRTOHEX()` Bytes als Hextext und `HEXTOSTR()` dekodiert Hexpaare. Voreingestellt sind die Namen der ursprünglichen `CT.LIB`. [DOS-Vergleich](../../referenz/dos/fall140/README.de.md)

[Zahlen und Bytes](../../referenz/dos/fall24) · [Binäre Konvertierungen](../../referenz/dos/fall43/README.de.md)

## Datum, Zeit und Mathematik

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `ADDMONTH([dDatum [, nMonate]])` | Verschiebt ein Datum um ganze Monate und begrenzt den Tag auf das Monatsende. |
| `BOM([dDatum])`, `EOM([dDatum])`, `BOQ([dDatum])`, `EOQ([dDatum])`, `BOY([dDatum])`, `EOY([dDatum])` | Liefern Beginn oder Ende des Monats, Quartals oder Jahres des Datums. |
| `DOY([dDatum])`, `QUARTER([dDatum])`, `WEEK([dDatum])`, `WOM([dDatum])` | Liefern Tag im Jahr, Quartal, Kalenderwoche oder Woche im Monat. |
| `ISLEAP([dDatum])`, `LASTDAYOM([dDatumOderMonat])` | Prüfen auf ein Schaltjahr bzw. liefern den letzten Tag des Monats als Zahl. |
| `CTODOW(cTag)`, `CTOMONTH(cMonat)`, `NTOCDOW(nTag)`, `NTOCMONTH(nMonat)` | Wandeln Wochentags- und Monatsnamen in ihre Nummern und zurück. |
| `DMY([dDatum [, lPunkt]])`, `MDY([dDatum])` | Formatieren ein Datum mit ausgeschriebenem Monatsnamen und Tag bzw. Monat zuerst. |
| `TIMEVALID(cZeit)`, `TIMETOSEC([cZeit])`, `SECTOTIME(nSekunden [, lHundertstel])` | Prüfen oder konvertieren Zeitangaben im Tools-Zeitformat. |
| `PI()`, `DTOR(nGrad)`, `RTOD(nBogenmass)` | Liefern Pi oder konvertieren zwischen Grad und Bogenmaß. |
| `SIN(nWinkel)`, `COS(nWinkel)`, `TAN(nWinkel)`, `COT(nWinkel)` | Berechnen trigonometrische Werte aus Winkeln im Bogenmaß. |
| `ASIN(nWert)`, `ACOS(nWert)`, `ATAN(nWert)`, `ACOT(nWert)`, `ATN2(nY, nX)` | Berechnen Umkehrfunktionen bzw. den Winkel aus zwei Koordinaten. |
| `LOG10(nWert)`, `CEILING(nWert)`, `FLOOR(nWert)`, `SIGN(nWert)` | Berechnen Zehnerlogarithmus, obere oder untere Ganzzahl bzw. Vorzeichen als −1, 0 oder 1. |
| `MANTISSA(nWert)`, `EXPONENT(nWert)` | Liefern Bestandteile der Binärdarstellung. |
| `CELSIUS(nFahrenheit)`, `FAHRENHEIT(nCelsius)` | Rechnen Temperaturen um. |
| `GETPREC()`, `SETPREC([nStellen])` | Lesen oder setzen die gespeicherte Tools-Präzision von 1 bis 16. Die Ausgabe verwendet weiterhin das Clipper-Dezimalformat. |
| `FACT(nZahl)` | Berechnet die Fakultät im unterstützten Ganzzahlbereich. |
| `FV(nRate, nZins, nPerioden)`, `PV(nRate, nZins, nPerioden)`, `PAYMENT(nKapital, nZins, nPerioden)` | Berechnen Endwert, Barwert bzw. die gleichbleibende Zahlung für das unterstützte Rentenmodell. Zinssätze werden pro Periode als Faktor übergeben, etwa `0.05`. |
| `PERIODS(nKapital, nRate, nZins)`, `RATE(nKapital, nRate, nPerioden)` | Ermitteln Laufzeit oder periodischen Zinssatz aus den übrigen Größen. |

[Kalenderfunktionen](../../referenz/dos/fall10) · [Trigonometrie](../../referenz/dos/fall55/README.de.md) · [Finanzfunktionen](../../referenz/dos/fall70/README.de.md)

## Dateien und Verzeichnisse

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `FILESEEK([cMaske [, nAttribute [, lExakt]]])` | Startet eine Dateisuche oder setzt sie ohne Maske fort. Rückgabe ist der Name oder eine leere Zeichenkette. Die Reihenfolge folgt der Aufzählung des Host-Dateisystems und kann von DOS abweichen. |
| `FILENAME()`, `FILEATTR([cMaske [, nAttribute]])`, `FILESIZE(…)`, `FILEDATE(…)`, `FILETIME(…)` | Lesen Name und Metadaten des Treffers. Ein Maskenargument startet bei den Metadatenfunktionen eine neue Suche. |
| `SAVEFSEEK()`, `RESTFSEEK(cZustand)` | Sichern den Suchkontext bzw. stellen ihn in derselben Runtime wieder her. Der Suchcursor wird beim weiteren Lesen vorgerückt. |
| `FILESTR(cDatei [, nAnzahl [, nOffset [, lBisCtrlZ]]])` | Liest einen Dateiausschnitt als CP437-Text. Pro Aufruf werden höchstens 65.520 Bytes gelesen. |
| `STRFILE(cText, cDatei [, lUeberschreiben [, nOffset [, lKuerzen]]])` | Schreibt eine CP437-Bytefolge. Die Arbeitsweise hängt auch von `CSETSAFETY()` ab. |
| `FILECOPY(cQuelle, cZiel [, lOffenHalten])`, `FILECCONT(cZiel)` | Kopieren eine Datei oder setzen eine offen gehaltene Kopie fort. Rückgabe ist die Anzahl kopierter Bytes des Aufrufs. |
| `FILECOPEN()`, `FILECCLOSE()`, `FILECDATI([lZeitstempel])` | Fragen und beenden eine offene Kopie bzw. lesen oder setzen die Übernahme des Zeitstempels. |
| `FILEAPPEND(cQuelle, cZiel)`, `FILEMOVE(cQuelle, cZiel)` | Hängen eine Datei an oder verschieben sie. |
| `FILEDELETE(cMaske [, nAttribute])`, `FILECHECK(cDatei)`, `FILEVALID(cDatei)` | Löschen passende Dateien, prüfen den Dateizugriff bzw. prüfen einen Namen nach dem Tools-Profil. |
| `TEMPFILE([cOrdner [, cEndung [, nAttribute]]])` | Legt eine temporäre Datei an und liefert ihren Namen. |
| `TRUENAME(cDatei)` | Liefert einen aufgelösten Hostpfad im unterstützten DOS-Pfadprofil. |
| `CSETSAFETY([lAktiv])`, `SETFCREATE([nAttribute])` | Lesen bzw. ändern die Tools-Optionen für das Überschreiben und die Dateierstellung. |
| `SETFATTR(cDatei, nAttribute)`, `SETFDATI(cDatei [, dDatum [, cZeit]])` | Ändern die abgebildeten Datei-Attribute bzw. den Zeitstempel. |
| `DIRCHANGE(cOrdner)`, `DIRMAKE(cOrdner)`, `DIRREMOVE(cOrdner)`, `DIRNAME([cLaufwerk])` | Wechseln, erstellen, entfernen oder ermitteln das Arbeitsverzeichnis. |

[Dateien und Metadaten](../../referenz/dos/fall48/README.de.md) · [Suche und Suchreihenfolge](../../referenz/dos/fall56/README.de.md)

## Datenbankinformationen

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `DATATYPE(xWert)`, `DATATYPE(@Variable)` | Liefert eine numerische Typkennung. Bei einer Referenz ist zusätzlich Bitwert 32 gesetzt. |
| `DBFSIZE()`, `DBFDSKSIZE()` | Liefern Größenwerte der aktuellen DBF für das Tools-Profil. |
| `FIELDNUM(cName)` | Liefert die einsbasierte Feldposition. |
| `FIELDTYPE(nFeld)`, `FIELDSIZE(nFeld)`, `FIELDDECI(nFeld)` | Liefern Typ, Breite und Anzahl der Dezimalstellen. |

[DBF-Funktionen](clipper-funktionen.de.md#datenbanken-felder-und-sperren)

## System und Laufwerke

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `DISKNAME()`, `DISKCHANGE([cLaufwerk])` | Melden den Laufwerksnamen oder versuchen den Wechsel im Hostprofil. |
| `DISKFREE([cLaufwerk])`, `DISKTOTAL([cLaufwerk])` | Liefern freien bzw. gesamten Speicherplatz in Bytes. |
| `DISKREADY([cLaufwerk [, lDOS]])`, `DISKREADYW(…)`, `DISKSTAT()` | Prüfen Bereitschaft bzw. Schreibbarkeit und lesen den Status der letzten Prüfung. |
| `DRIVETYPE([cLaufwerk])`, `DISKTYPE(…)`, `FLOPPYTYPE(…)`, `NETDISK(…)` | Fragen abgebildete Laufwerksmerkmale des Hosts ab. |
| `NUMDISKL()`, `NUMDISKF()`, `NUMDISKH()` | Melden die ermittelten logischen, Disketten- bzw. Festplattenlaufwerke. |
| `VOLSERIAL([cLaufwerk])` | Fragt die Seriennummer ab, soweit sie das Hostprofil bereitstellt. |
| `NUMFILES()`, `FILESMAX()`, `FILESFREE()` | Melden die abgebildeten Dateihandle-Grenzen bzw. freien Handles. |
| `GETCOUNTRY()`, `OSVER()`, `ENVPARAM()`, `GETENV(cName)` | Liefern Länderkennung, Hostbetriebssystem und Umgebungsinformationen. |
| `DOSPARAM()`, `EXENAME()` | Liefern die Startparameter als zusammengefügten Text bzw. den Programmpfad. |
| `MILLISEC(nDauer)`, `WAITPERIOD([nHundertstel])` | Warten eine Anzahl Millisekunden bzw. setzen eine Frist und melden, ob sie noch läuft. |
| `RAND([nStartwert])`, `RANDOM([lVorzeichen])` | Erzeugen einen Pseudozufallswert bzw. ein Zufallswort im unterstützten Tools-Profil. |
| `SSETBREAK([lAktiv])`, `SSETVERIFY([lAktiv])` | Lesen und setzen die abgebildeten Kompatibilitätsoptionen. |
| `TOOLVER([lPruefen])` | Gibt eine Kennung des Tools-Profils zurück. |

NetWare, NetBIOS, IPX/SPX, serielle DOS-Steuerung und direkter Zugriff auf Hardwareports oder Rohdatenträger liegen außerhalb des Profils. `NNETWORK()`, `NNETWHOAMI()`, `NNETSTAID()` und `NNETSTANUM()` sind Kompatibilitätswerte für einen lokalen Offlinebetrieb. [Host-Laufwerksprofile](../../referenz/dos/fall80/README.de.md)

## Textbildschirm und Fenster

Bildschirm- und Fensterkoordinaten beginnen bei 0. Ein Fenster kann einen beschreibbaren Innenbereich und einen Schatten haben.

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `WOPEN(nOben, nLinks, nUnten, nRechts [, lLeeren])` | Öffnet ein Textfenster und liefert seine Nummer. |
| `WSELECT([nFenster])`, `WCLOSE()`, `WACLOSE()`, `WNUM()` | Lesen oder wählen das aktive Fenster, schließen aktuell oder alle, bzw. geben die größte vergebene offene Fensternummer zurück. Fenster 0 ist die Grundfläche. |
| `WROW([lSichtbar])`, `WCOL(…)`, `WLASTROW(…)`, `WLASTCOL(…)` | Melden obere, linke, untere und rechte Fenstergrenze. |
| `WFROW([lRelativ])`, `WFCOL(…)`, `WFLASTROW(…)`, `WFLASTCOL(…)` | Melden die Grenzen des formatierbaren Innenbereichs bzw. die Randbreiten. |
| `WBOX([xRahmen])`, `WFORMAT([nOben, nLinks, nUnten, nRechts])` | Zeichnen einen Rahmen bzw. ändern die Innenränder des Fensters. |
| `WBOARD([nOben, nLinks, nUnten, nRechts])`, `WMODE([lOben, lLinks, lUnten, lRechts])` | Setzen den Fensterbereich und bestimmen, an welchen Seiten Fenster über ihn hinausragen dürfen. |
| `WMOVE(nOben, nLinks)`, `WCENTER([lZentrieren])` | Verschieben das aktive Fenster bzw. lassen es innerhalb der Fenstergrenzen positionieren. |
| `WSETMOVE([lErlaubt])`, `WSTEP(nZeilen,nSpalten)`, `KSETSCROLL([lAktiv])` | Steuern die interaktive Bewegung mit Rollen und den Pfeiltasten. Escape stellt die Ausgangsposition wieder her. |
| `WSETSHADOW([nAttribut])`, `SETBOXGROW([nDauer])`, `GETBOXGROW()` | Setzen den Schatten neuer Fenster oder verwalten die Zeitvorgabe für Rahmeneffekte. |
| `MAXROW()`, `MAXCOL()`, `NUMCOL()`, `SCREENSIZE([lPhysisch])` | Liefern gültige Maximalindizes, die Spaltenanzahl oder die Größe des Textspeichers in Bytes. Jede Zelle zählt zwei Bytes. |
| `GETSCRMODE()`, `SETSCRMODE(nModus)` | Fragen den DOS-Textmodus ab oder setzen ihn im unterstützten Rasterprofil. |
| `GETCLEARA()`, `GETCLEARB()`, `SETCLEARA([xAttribut])`, `SETCLEARB([xZeichen])` | Lesen bzw. setzen Attribut und Zeichen zum Löschen von Zellen. |
| `CLEAREOL([nZeile [, nSpalte]])`, `CLEARWIN([nOben, nLinks, nUnten, nRechts, xAttribut, xZeichen])` | Löschen den Rest einer Zeile oder einen Ausschnitt. |
| `CHARWIN(nOben, nLinks, nUnten, nRechts, xNeu [, xAlt])`, `COLORWIN(nOben, nLinks, nUnten, nRechts, xNeu [, xAlt])` | Ersetzen Zeichen bzw. Attribute innerhalb des Ausschnitts. |
| `CLEARSLOW([nDauer, nOben, nLinks, nUnten, nRechts, xZeichen])` | Löscht die angegebene Region schrittweise. |
| `COLORTON(xFarbe)`, `NTOCOLOR([nAttribut [, lSymbolisch]])` | Konvertieren zwischen Farbschreibweise und VGA-Attribut. |
| `COLORREPL(xNeu [, xAlt])`, `INVERTWIN([nOben, nLinks, nUnten, nRechts])`, `INVERTATTR([xAttribut])` | Ersetzen Attribute oder tauschen deren Farbanteile. |
| `SCREENATTR([nZeile [, nSpalte]])`, `SCREENSTR([nZeile [, nSpalte [, nAnzahl]]])` | Lesen ein Attribut bzw. Zeichen aus dem sichtbaren Textbild. |
| `STRSCREEN(cZellen [, nZeile [, nSpalte]])`, `SCREENMIX(cText, cAttribute [, nZeile [, nSpalte]])` | Schreiben Zeichen-/Attributpaare oder Text mit separaten Attributen. |
| `SAYSCREEN(cText [, nZeile [, nSpalte]])` | Schreibt Text an der gewählten Stelle unter Beibehaltung seiner Zielattribute. |
| `SCREENMARK(cText [, xAttribut [, lCase [, lAlle [, cDavor [, cDanach]]]]])` | Sucht und markiert Text auf dem Bildschirm. |
| `SCREENFILE(cDatei [, lUeberschreiben [, nOffset [, lKuerzen]]])`, `FILESCREEN(cDatei [, nOffset])` | Speichern bzw. laden Textzellen als Zeichen-/Attributbytes. |
| `SAYDOWN(cText [, nDauer, nZeile, nSpalte])`, `SAYSPREAD(…)`, `SAYMOVEIN(…)` | Geben Text senkrecht, aus der Mitte oder als Einlaufeffekt aus. |
| `SHOWTIME([nZeile, nSpalte, lKurz, xFarbe, lZwoelfStunden])` | Steuert die Uhranzeige im Textprofil. |

[Textausgabe und Attribute](../../referenz/dos/fall57/README.de.md) · [Fenster und Tastatur](../../referenz/dos/fall81) · [Host-Darstellung](../textbildschirm.de.md)

## Eingabe und Laufzeitoptionen

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `COUNTGETS()`, `CURRENTGET()` | Melden Anzahl bzw. Position der aktiven GETs. |
| `GETFLDROW([nGET])`, `GETFLDCOL([nGET])`, `GETFLDVAR([nGET])` | Fragen Zeile, Spalte bzw. Variablennamen eines GET ab. |
| `GETINPUT(cStart [, nZeile [, nSpalte [, lAnzeigen [, cPrompt]]]])`, `GETSECRET(…)` | Öffnen ein einzelnes Eingabefeld. `GETSECRET()` zeigt die Eingabe mit Sternchen. |
| `CSETCURS([lSichtbar])`, `SETCURSOR([nForm])` | Lesen und setzen Sichtbarkeit bzw. Form des Textcursors. |
| `KEYSEND(cTasten)`, `DSETTYPE()`, `SETLASTKEY(nTaste)`, `NUMFKEY()` | Speisen Eingabe ein, lesen die Puffergröße, setzen den letzten Tastencode bzw. melden die abgebildete Zahl der Funktionstasten. |
| `KEYREAD()`, `CSETKEY()` | Liefern die gepackte Tastenhistorie bzw. den vom Tools-Header erfassten Prozedurnamen. |
| `SAVEGETS()`, `RESTGETS(xZustand)` | Sichern bzw. laden die dynamische GET-Liste. |
| `SAVECURSOR()`, `RESTCURSOR(xZustand)` | Sichern bzw. laden Cursorposition und Cursorform. |
| `SAVESETKEY()`, `RESTSETKEY(xZustand)` | Sichern bzw. laden die Tastenbelegungen für `READ`. |
| `CSETDATE()`, `CSETDECI()`, `CSETDEFA()`, `CSETPATH()` | Lesen Datumsformatkennung, Dezimalstellen, Standardverzeichnis bzw. Suchpfad. |
| `CSETALL([cZustand])` | Liest das Tools-Laufzeitprofil und kann unterstützte Einstellungen aus einem zuvor gespeicherten Zustand übernehmen. |
| `CSETCENT([lAktiv])`, `CSETCONF(…)`, `CSETDELE(…)`, `CSETESCA(…)`, `CSETEXAC(…)`, `CSETEXCL(…)`, `CSETSOFT(…)`, `CSETUNIQ(…)` | Lesen oder ändern Optionen für Jahrhundert, Bestätigung, Löschmarkierungen, Esc, Textvergleich, exklusives Öffnen, Softseek und eindeutige Indizes. |

[Gesicherter Eingabezustand](../../referenz/dos/fall64/README.de.md) · [Referenz für das Clipper-Formular](clipper-befehle.de.md#bildschirm-tastatur-und-formulare)

## DOS-Vergleiche für das portable Tools-3-Profil

Der historische Katalog enthält 813 Einträge. 461 Funktionsnamen sind in Plypper registriert und kommen in DOS-Vergleichsprogrammen vor. 351 Einträge betreffen Geräte oder Dienste außerhalb des portablen Profils. Ein Eintrag fasst die CSET-Schalter zusammen. Die Vergleiche decken die jeweils beschriebenen Argumente, Geräteprofile und Ausgaben ab.

Für Dateien verarbeitet `COM_CRC()` auch Startwerte und eigene Polynome. `SETDATE()` und `SETTIME()` ändern die Uhr der laufenden VM. Bei `FILESEEK()` bestimmt die Reihenfolge der Verzeichniseinträge die Reihenfolge der Treffer. Zum Vergleich mit FAT dient Fall 56.

Messungen der XT-Prozessorgeschwindigkeit mit `SPEED()` und Zugriffe auf segmentierten DOS-Speicher mit `PEEKSTR()` liegen außerhalb des portablen Profils. Der Verzeichniseintrag `CSETxxxx` im Handbuch steht für die einzelnen benannten CSET-Schalter.

Die direkte Druckausgabe verwendet das Host-Druckprofil. Bei `GETSHARE()` und `SETSHARE()` ist der numerische Tools-Schalter geprüft, die gegenseitige Sperrwirkung mehrerer DOS-Prozesse auf einer Netzfreigabe bleibt unbestätigt. Die Fälle für BIOS-Eingabe und Headerzuordnungen verwenden auch `CTKBD.CH` und `CTSCAN.CH`.

- [Fensterbewegung mit Rollen · 136](../../referenz/dos/fall136/README.de.md)
- [VGA-Seiten, Palette und Schriften · 137](../../referenz/dos/fall137/README.de.md)
- [BIOS-Tastatur und Eingabefelder · 138](../../referenz/dos/fall138/README.de.md)
- [Druckausgabe, Spooler und Systemschalter · 139](../../referenz/dos/fall139/README.de.md)
- [Konvertierung, Prüfsummen, Dateien und DOS-Uhr · 140](../../referenz/dos/fall140/README.de.md)
- [CT.CH, Schreibschutz, Bildschirmuhr und Zeitgeber · 141](../../referenz/dos/fall141/README.de.md)
- [Tastaturregeln aus CT.CH · 142](../../referenz/dos/fall142/README.de.md)
- [Datenträgerkennung und FAT-Prüfsumme · 143](../../referenz/dos/fall143/README.de.md)
