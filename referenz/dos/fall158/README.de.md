# Fall 158 · RCOOP-Exporte, Header und Konfiguration

[English](README.md)

Die Linkerdatei fordert eine vollständige Blinker-Karte an. Das Prüfprogramm zieht alle elf Module der RCOOP.LIB hinzu und stellt drei Rückruffunktionen der Anwendung bereit. Der Runner gleicht die 174 öffentlichen Symbole einschließlich der Moduleinstiege mit dem Inventar aus der installierten Bibliothek ab. Die auf zehn Zeichen gekürzten Namen entsprechen der Schreibweise des DOS-Linkers. [Inventar](erwartet/EXPORTS.TXT) · [Linkerdatei](programm.lnk)

Dasselbe PRG prüft die Headerbefehle für öffentliche Variablen und Vorgabewerte sowie für Konfigurationsvariablen, Menüleisten, Popups und Menüeinträge. Es liest die gespeicherten Optionen direkt aus der DBX zurück, darunter Bereich, Standardwert, Prüfblöcke, Kennzeichen für ausgeblendete Variablen und übersetzte Beschreibungen. Hinzu kommen Fehlerobjekte, Konvertierungen, Referenzparameter und die Netzwerkauskünfte einer DOS-Installation ohne NetWare-Server. Beide installierten Header sind inhaltsgleich. [Prüfprogramm](CHECK.PRG) · [109 erwartete Ausgabezeilen](erwartet/RESULT.TXT)

Das Programm erstellt die Konfigurationstabelle mit IDX-Index, weist einen doppelten Eintrag zurück und schreibt eine INI-Datei. Der Vergleich umfasst die gesamte Datei einschließlich DOS-Zeilenenden und Dateiendezeichen. `python3 referenz/programm.py fall158` prüft die gespeicherten Ergebnisse. Mit `--dos` wird neu gelinkt und unter DOS ausgeführt. [Erwartete INI-Datei](erwartet/CHECK.INI) · [Testumgebung](../../../docs/referenz/rcoop.de.md)
