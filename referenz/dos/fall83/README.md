# Fall 83 – Textmenü und Tastendialog

[English](README.en.md)

`@ … PROMPT` schreibt Menüeinträge ins Textfenster. `MENU TO` prüft die
Startauswahl, Navigation per Pfeiltasten, Pos1 und Ende, Auswahl mit Enter,
Bildtasten und Anfangsbuchstaben sowie den Abbruch mit Esc. Das Protokoll
erfasst unter anderem `SET WRAP`, den Zielwert, sichtbare VGA-Attribute
und die Cursorposition nach dem Menü. Zusätzlich werden Cursorpositionierung
mit `@ Zeile, Spalte` und `WAIT` mit Standardtext und Ausgabevariable geprüft.

21 Ausgabezeilen, die Compilerdiagnosen und der Programmstatus stimmen
mit CA-Clipper 5.3 Intl. in DOSBox-X überein.

```sh
python3 referenz/programm.py fall83
python3 referenz/programm.py --dos fall83
```
