# Fall 97 – DBF-Import und -Export mit DBFNTX

[English](README.en.md)

Der Fall erstellt eine DBF mit Zeichen-, Zahlen-, Datums-, logischen und Memo-Feldern. `COPY TO` prüft die kontrollierende Indexreihenfolge, Filter, Löschmarkierungen und die Spaltenreihenfolge bei `FIELDS`. Die Ausgaben halten auch die Datensatzposition nach `FOR`, `WHILE`, `NEXT`, `RECORD` und `REST` fest. Bei `RECORD` und `NEXT` mit Start auf einem ausgeblendeten Datensatz übernimmt CA-Clipper diesen Datensatz.

`APPEND FROM` importiert nach Feldnamen in eine anders aufgebaute DBF. Der Test prüft die Rundung im schmaleren Zahlenfeld, die unveränderten Zusatzfelder, Memos und eine Suche im bereits geöffneten Zielindex. Neben den 87 Ausgabezeilen vergleicht der Runner die Felddefinitionen und Datensätze der DBF-Dateien.

```sh
python referenz/programm.py fall97
python referenz/programm.py --dos fall97
```
