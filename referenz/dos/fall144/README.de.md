# Fall 144 · TPC-Profile, Übertragungspakete und Serienbriefe

[English](README.md)

Das Originalprogramm ruft die 16 TPC-Modulprozeduren auf, fragt die DOS-Fehlertexte von −1 bis 100 ab und baut ein JoMod-Paket mit einem Nullbyte und dem Byte 255. Es liest alle Paketfelder aus, verändert ein Datenbyte und prüft gespeicherte und errechnete Werte. Weitere Aufrufe fügen Memozeilen ein, ändern und löschen sie, erstellen INI-Dateien mit Sicherung und setzen DBF-Felder in einen Brief ein. Der Vergleich prüft per Referenz veränderte Argumente, die wiederhergestellte Satzposition und das Schließen einer für den Serienbrief geöffneten DBF.

Die vier erzeugten Dateien werden ebenfalls byteweise verglichen. In `NEW.CFG` stehen zwei gleich geschriebene Abschnittsüberschriften, weil die übergebenen Abschnitte `a` und `A` hießen. `NEW.SIK` enthält die Vorgängerdatei. `SETUP.INI` und ihre Sicherung `SETUP.BAK` enthalten das DOS-Dateiendzeichen.

Der letzte Abschnitt läuft mit dem CTGR-Treiber und prüft das Füllzeichen, die Monochrompalette sowie die Farbattribute der Titelzeile und des Innenbereichs.

```sh
python3 referenz/programm.py fall144
TPC_ROOT=/pfad/zur/installation python3 referenz/programm.py --dos fall144
```

Für den Originallauf die Clipper-Referenzumgebung und eine eigene TPC-Installation mit `LIB/TPC.LIB`, `LIB/CT.LIB`, `LIB/SUPERCLS.LIB` und `OBJ/CTGR.OBJ` bereitstellen. Die Referenzbibliothek hat die SHA-256-Prüfsumme `c6e43357b6ff54efb1f4fa9678a8e3e78cf8241ca67fe7a8c133d3b514046242`. Der Runner legt für DBF, Profile und Sicherungen ein neues Arbeitsverzeichnis an. [Prüfprogramm](CHECK.PRG) · [DOS-Ausgabe](erwartet/RESULT.TXT) · [TPC-Funktionsreferenz](../../../docs/referenz/tpc.de.md)
