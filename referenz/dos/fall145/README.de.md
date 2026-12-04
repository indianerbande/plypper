# Fall 145 — TPC-Tabellenbrowser, Eingabemasken und Sperren

[English](README.md)

Das Clipper-Programm legt eine eigene DBF an und führt dieselben Aufrufe mit der installierten DOS-TPC.LIB und in Plypper aus. Die 33 Ausgabezeilen prüfen folgende Eigenschaften.

- `NETUSE(Datei, exklusiv, Sekunden)` öffnet die Datei im aktuellen Arbeitsbereich. Der Fall prüft den Standardalias und die Erfolgswerte von `NETAPPEND`, `NETRLOCK` und `NETFLOCK`. Plypper verwendet die Satz- und Dateisperren des DBF-Treibers. Die Python-Tests halten zusätzlich eine konkurrierende Sperre und prüfen Wiederholung, Zeitablauf und Satzanzahl.
- `XBROWSE` und `BROWSE` liefern ohne offene Tabelle NIL. Mit geöffneter Tabelle sendet der Test Navigations-, Such- und Abschlusstasten, prüft die Satzposition und vergleicht den gesicherten Bildschirm. Erreicht Escape die äußere Tastaturabfrage, kann eine bereits angeforderte Bewegung entfallen.
- `LETTER1ST`, `JUMP2`, `SEARCH` und `SEARCHMORE` arbeiten auf der gewählten Spalte oder Satznummer. Die Suche findet zwei Treffer und behält nach dem letzten Suchversuch den zweiten Treffer bei. `SHEET`, `STRUCTINFO`, `DATEIINFO` und `KEYHELP` stellen den Bildschirm des Aufrufers wieder her. Der Vergleich prüft diesen Zustand und die Statuszeile von `DBSTATUS`. Die vorübergehend sichtbaren Hilfe- und Dialoginhalte sind nur über ihre Bedienung abgedeckt.
- `CLEANUP` entfernt gelöschte Sätze. `XAPPEND` ruft eine Eingabemaske über ihren Namen auf und markiert den zuletzt verworfenen Satz als gelöscht. Eigene Implementierungen von `EINGABE` und `JANEIN` liefern im Test reproduzierbare Antworten.
- `ADDFIELD` liefert bei falscher Parameteranzahl 2 und bei vorhandenem Feld 1. Das Öffnen einer fehlenden DBF löst den DBFNTX-Fehler 1001 aus. Im Erfolgsfall liefert die Funktion 0, ergänzt das Feld, übernimmt die Sätze und legt die alte DBF als DBK ab. Der Test gibt für `TEMPFILE()` einen alphabetischen Dateinamen vor. Die Originalfunktion kann einen rein numerischen temporären Alias erzeugen, den Clipper vor der Strukturkopie ablehnt. Plypper baut die neue Tabelle direkt auf. Ein Python-Test prüft zusätzlich Memo-Inhalte, zuvor gelöschte Sätze und die Originalbytes in der Sicherung.

```sh
python3 referenz/programm.py fall145
python3 referenz/programm.py --dos fall145
python3 -m unittest discover -s tests -p test_tpc_tables.py
```
