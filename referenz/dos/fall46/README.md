# Fall 46 – Mehrzeilige Codeblöcke

[English](README.en.md)

Das Programm setzt Blockparameter und Ausdrücke mit einem Semikolon am
Zeilenende fort. Es prüft mehrere Auswertungen desselben Blocks, den Zugriff
auf eine eingefangene Variable, einen verschachtelten Block und einen Block,
der nach der Rückkehr seiner Erzeugerfunktion weiter auf seinen lokalen
Zustand zugreift. Die acht Ergebniszeilen, Compilerdiagnosen und der
Exit-Status stimmen mit CA-Clipper 5.3 Intl. überein.

Ein Kommentar hinter dem Semikolon lässt die Fortsetzung bestehen. Eine
Leerzeile oder eine reine Kommentarzeile ohne Semikolon beendet sie. Ein
Stern am Zeilenanfang kann in einer fortgesetzten Anweisung der
Multiplikationsoperator sein. Die Clipper-Dokumentation beschreibt Codeblöcke
als Ausdruckslisten. [CA-Clipper-5.3-Handbuch](https://www.itlnet.net/programming/program/reference/c53g01c/ng418f5.html)

```sh
python3 referenz/programm.py fall46
python3 referenz/programm.py --dos fall46
```
