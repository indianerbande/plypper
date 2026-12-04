# Fall 142 — Tastaturkompatibilität mit CT.CH

[English](README.md)

Mit CT.CH hinterlegt `SET KEY … TO` den Prozedurnamen für `CSETKEY()`. Beim Löschen der Belegung entfällt auch der Name. `SAVESETKEY()` und `RESTSETKEY()` sichern mit diesem Header zusätzlich die Prozedurnamen. Das Array enthält die gepackten Tastencodes, die Codeblöcke und eine interne Zeichenkette für die Prozedurtabelle.

Der Header schaltet die gesamte Anwendung auf die Summer-’87-Codierung um. `KEYREAD()` liefert ASCII-Zeichen als Zeichenbyte/Null und erweiterte Tasten als Scanbyte/Eins. Der Fall prüft beides mit BIOS-Eingaben. `SET TYPEAHEAD TO` leert den Tools-Verlauf. Der DOS-Vergleich erfasst auch `INKEYTRAP()` vor und nach dem ersten gewöhnlichen `INKEY()` sowie Aufrufer, Zeilennummer und Variablennamen beim Aufruf einer gebundenen Prozedur.

```sh
python3 referenz/programm.py fall142
python3 referenz/programm.py --dos fall142
```
