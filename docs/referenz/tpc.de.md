# TPC.LIB

[English](tpc.md)

Plypper unterstützt die 93 exportierten Namen der installierten TPC-Bibliothek. Für Programme, die beim Linken TPC zuerst laden, lässt sich die Namensauflösung beim Start einstellen. Das betrifft `GET`, `ISDBF`, `FILESELECT`, `EINGABE`, `JANEIN` und `WAITFORKEY`. Beispielsweise gibt `GET()` bei TPC `NIL` zurück. Im Standardprofil bezeichnet der Name die GET-Klasse von Clipper. Programmeigene Routinen haben in beiden Fällen Vorrang.

```sh
PLYPPER_LIBRARY_PROFILE=tpc python3 -m plypper run app.ply
```

In PowerShell vor dem Start `$env:PLYPPER_LIBRARY_PROFILE = "tpc"` setzen. Die Funktionen gehören zur Plypper-Laufzeit. Die lizenzierten DOS-Dateien werden nur für einen neuen Originallauf benötigt.

| Bereich | Funktionen | DOS-Vergleich |
| --- | --- | --- |
| INI-Dateien und Memozeilen | `PROFILEGET`, `PROFILEPUT`, `MAKEINI`, `LOADINI`, `SAVEINI`, `INIFILE`, `ADDLINE`, `DELLINE`, `CHANGELINE` | [Fall 144](../../referenz/dos/fall144/README.de.md) |
| Übertragungspakete | `JMB_CRT`, `IS_JMB`, `JMB_TYPE`, `JMB_INFO`, `JMB_ORGSIZ`, `JMB_DATSIZ`, `JMB_BLKNUM`, `JMB_XPECT`, `JMB_HEAD`, `JMB_DATA`, `JMB_CHK`, `JMB_CRC`, `JMB_CHECK` | [Fall 144](../../referenz/dos/fall144/README.de.md) |
| Serienbriefe und Hilfsfunktionen | `TRANSDB`, `UPRIGHT`, `DELEXT`, `EXTENSION`, `CHECKPRN`, `DOSERRNAME` | [Fall 144](../../referenz/dos/fall144/README.de.md) |
| Tabellenansichten, DBFs und Sperren | `BROWSE`, `XBROWSE`, `LETTER1ST`, `SHEET`, `DATEIINFO`, `STRUCTINFO`, `JUMP2`, `SEARCH`, `SEARCHMORE`, `KEYHELP`, `XAPPEND`, `DBSTATUS`, `CLEANUP`, `ADDFIELD`, `NETAPPEND`, `NETFLOCK`, `NETRLOCK`, `NETUSE` | [Fall 145](../../referenz/dos/fall145/README.de.md) |
| Bildschirm, Menüs, Passwort und Schrift | `FLAGGE`, `COLORDEF`, `SHADOWBOX`, `EINGABE`, `JANEIN`, `WAITFORKEY`, `TASTE`, `FORUPDATE`, `MENUMASK`, `SHOWERROR`, `NACHFRAGE`, `POPUP`, `POPUP2`, `DRAWCHAR`, `ASC2BIGSTR`, `GETPWD`, `SETTPCFONT` | [Fall 146](../../referenz/dos/fall146/README.de.md) |
| Dateien, Verzeichnisse und Auswahl | `GETFILE`, `LAUFWERKE`, `ISDBF`, `KINDOFFILE`, `PATHVALID`, `PICKFIELD`, `FILESELECT`, `GETMEDIA`, `GETPATHES`, `GETFILES`, `FSELDATACF`, `WHOLEPATH`, `SCANPATH`, `LOOKING4` | [Fall 147](../../referenz/dos/fall147/README.de.md) |

Die übrigen 16 Namen sind Modulprozeduren. Ein direkter Aufruf von `FILES`, `NETZWERK`, `RSC`, `RSC2`, `SAA`, `TABEDIT`, `TOOLS`, `TABELLE`, `GET`, `PROFILE`, `SERFUNC`, `DFUTOOL`, `SECURITY`, `DOSERRN`, `BIGLETTR` oder `DBTOOL` liefert jeweils `NIL`. [DOS-Ergebnisse](../../referenz/dos/fall144/erwartet/RESULT.TXT)

## Profile lesen und Übertragungspakete prüfen

`ProfileGet(cAbschnitt, cSchluessel, cDatei)` sucht ohne Beachtung der Großschreibung den ersten Abschnitt und Schlüssel mit passendem Anfang. Leerzeichen direkt nach dem Gleichheitszeichen gehören zum Wert. `ProfilePut()` gibt `NIL` zurück und lässt die Datei unangetastet. `MakeIni()` sichert eine bestehende Datei als `.SIK`. `SaveIni(cDatei, cText)` versucht, die alte Datei nach `.BAK` umzubenennen, wartet auf eine Taste und schreibt das neue Memo mit DOS-Dateiendzeichen. `IniFile([cEndung])` sucht im Arbeitsverzeichnis nach einer Datei mit dem Namen des laufenden Programms. [Profil- und Sicherungsdateien im Vergleich](../../referenz/dos/fall144/README.de.md)

`JMB_Crt(cTyp, nOriginalgroesse, cInfo, nBlock, cDaten)` erzeugt eine binäre Zeichenfolge mit 29 Byte Kopfdaten, Nutzdaten, Prüfsumme, CRC und Endekennung. `IS_JMB()` prüft die Kennungen und die angegebene Länge. `JMB_CHECK()` liefert im DOS-Original auch für die absichtlich beschädigten Pakete aus Fall 144 wahr. Für eine Integritätsprüfung lässt sich `L2BIN(JMB_CHK(b))` mit `L2BIN(CHECKSUM(JMB_DATA(b)))` und `JMB_CRC(b)` mit `COM_CRC(JMB_HEAD(b) + JMB_DATA(b))` vergleichen. Der Bytevergleich der Prüfsumme erfasst auch Werte mit gesetztem Vorzeichenbit. [Beispiele für unveränderte und beschädigte Pakete](../../referenz/dos/fall144/CHECK.PRG)

`TransDB(cText, nSatz [, cDatei])` ersetzt Platzhalter wie `{FELD:NAME}`, `{DATUM:PUNKT}` und `{DATUM:ALPHA}`. Die Funktion arbeitet in der offenen DBF und stellt die Satzposition wieder her. Öffnet sie die übergebene Datei selbst, schließt sie diese anschließend. Der Aufruf setzt das deutsche Datumsformat mit vierstelliger Jahreszahl. Die Dateiauswahl verwendet Hostpfade und die verfügbaren Laufwerke. Der Druckerstatus folgt dem virtuellen Drucker von Plypper. [Serienbriefvergleich](../../referenz/dos/fall144/README.de.md) · [Dateiauswahl im Vergleich](../../referenz/dos/fall147/README.de.md)
