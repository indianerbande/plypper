# Fall 139 · Laufzeitschalter, Drucker und Geräteabfragen der Tools 3

[English](README.md)

Der Fall vergleicht die PRG-Ausgabe mit Clipper 5.3 und CT53.LIB. Er prüft die einzelnen CSET-Schalter und ihre Position im 21 Zeichen langen Zustand von `CSETALL()`. Hinzu kommen die GET-Begrenzer, der Druckrand, der Schreibschutzschalter, die Funktionstastenbelegung über `CT.CH` und die Memo-Erkennung vor und nach dem Öffnen einer DBF.

Beide Druckdateien gehen byteweise in den Vergleich ein. `OUT.PRN` enthält übersetzten Text und anschließend alle 256 Bytewerte für beide Einstellungen von `PRINTFILE()`. Standardmäßig wandelt die Funktion die weichen Zeilenumbrüche LF (138) und CR (141) in LF und CR um. Mit `.T.` bleiben die Bytes erhalten. `NORMAL.PRN` prüft die Zeichenübersetzung bei `SET PRINTER ON` und den Druckrand auf Leerzeilen. `SETPXLAT(0, cSaved)` stellt eine gesicherte 256-Byte-Tabelle wieder her. Eine Ersetzung über ihr Ende hinaus löscht die Tabelle.

`ERRORCODE(.T.)` meldet das Ergebnis der letzten Tools-Dateioperation. `ERRORCODE()` liefert den letzten DOS-Fehler und setzt das Tools-Ergebnis zurück. Der Fall prüft fehlende Dateien und Verzeichnisse, ein bereits vorhandenes Verzeichnis, eine erfolglose Suche und das erfolgreiche Kopieren nach einem Fehler. `DOSERROR(n)` verwaltet einen getrennten vorzeichenlosen 16-Bit-Wert.

Plypper bietet einen logischen Parallelport. Direkte Ausgaben an LPT1 landen in der Standard-PRN-Datei des Programms. `SET PRINTER TO` wählt das Ziel für die reguläre Druckausgabe. `PRINTSCR()` schreibt den Textbildschirm, bei aktivem `PRINTSCRX()` für LPT1 mit Ersatzzeichen für Steuercodes. `TOF()` prüft Druckzeile und Druckspalte. `SPOOLACTIV()` meldet einen inaktiven DOS-PRINT-Dienst. Die Warteschlangenabfragen liefern den dazugehörigen Leerzustand. Die Anbindung eines physischen Parallelports oder der Druckwarteschlange des Betriebssystems liegt außerhalb dieses Profils.

CPU- und Bildschirmabfragen beschreiben das DOS-Kompatibilitätsprofil mit einem AT-System (Modellcode 252), 486, VGA und numerischem Koprozessor. `NUMBUFFERS()` meldet die 50 Puffer der DOS-Referenzkonfiguration. Bei den Grafikkartenabfragen prüft `.T.` die installierte Karte, der Standardwert die emulierbaren Modi. IPX und SPX sind abwesend. Die PPC-Pufferabfragen melden ungültige Handles. Vier NetWare-Abfragen prüfen zudem den Netzwerkstatus und die Identität der lokalen Arbeitsstation ohne Verbindung. `ISDEBUG()` erkennt den aktiven Plypper-Debugger. `CSETCLIP()` liest numerische Optionen der Umgebungsvariablen `CLIPPER` beim Start. `SOUND()` unterstützt einzelne Töne und gepackte Tonfolgen mit Hundertstelsekunden oder Timer-Ticks. Im interaktiven Terminal nutzt Plypper die verfügbare Audioausgabe, bei automatisierten Läufen hält es die Dauer ein. Der Vergleich prüft die Rückgaben. Physische Tonausgabe und Druckerhardware sind im Lauf nicht enthalten.

```sh
python3 referenz/programm.py fall139
python3 referenz/programm.py --dos fall139
```

[Referenz der Tools 3](../../../docs/referenz/clipper-tools.de.md)
