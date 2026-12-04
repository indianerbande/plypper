# Fall 140 – Konvertierung, Prüfsummen, Dateien und DOS-Uhr

[English](README.md)

Der Vergleich prüft `INTNEG()` und `INTPOS()` mit Zahlen und Hextext, `NUMLINE()` und `MAXLINE()` an Zeilengrenzen sowie `ZEROINSERT()` und `ZEROREMOVE()` mit binären CP437-Daten. `CRYPT()` wird gegen feste Ausgabebytes des Originals geprüft. `COM_CRC()` verarbeitet Teilblöcke, Startwerte und benutzerdefinierte Polynome. Der CRC von „123456789“ ist mit dem Standardpolynom 12739.

`DELETEFILE()` und `RENAMEFILE()` werden mit fehlenden Dateien, belegtem Ziel, erfolgreichem Umbenennen und Löschen verglichen. `GETSHARE()` und `SETSHARE()` führen die numerische Tools-Einstellung im Prozess. Der Fall prüft den zurückgelesenen Modus. Betriebssystemübergreifende Dateisperren sind damit nicht geprüft.

`STOD()` liest ein Datum im Format JJJJMMTT. `SETDATE()` und `SETTIME()` stellen die Uhr der laufenden Plypper-Instanz. `DATE()`, `TIME()`, `SECONDS()`, Kalenderfunktionen und die Bildschirmuhr verwenden sie. Der Vergleich lässt bei Messungen der laufenden DOS-Uhr eine Abweichung unter zwei Sekunden zu.

Der Test ruft die Hexfunktionen unter den Namen der gepatchten `CT53.LIB` auf. Für ein solches Programm wählt `PLYPPER_CT_LIBRARY=CT53` die passenden Namen. Fall 35 prüft die ursprüngliche `CT.LIB`.

```sh
python3 referenz/programm.py fall140
python3 referenz/programm.py --dos fall140
```
