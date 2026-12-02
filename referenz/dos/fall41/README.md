# Fall 41 – Tabulatoren

[English](README.en.md)

`TABEXPAND()` füllt bis zum nächsten Tabstopp auf. `TABPACK()` fasst zwei oder mehr Füllbytes zu einem Tabulator zusammen, wenn die Folge genau an einem Tabstopp endet. Vorhandene Tabulatoren und die von Clipper Tools erkannten harten und weichen Zeilenumbrüche setzen die Spaltenzählung zurück. Innerhalb eines mit einfachen oder doppelten Anführungszeichen begonnenen Abschnitts bleiben die Füllbytes erhalten. Ein Zeilenumbruch beendet diesen Abschnitt.

Die 58 Ausgabezeilen werden als Hexadezimalwerte verglichen. So bleiben Nullbytes, erweiterte DOS-Steuerzeichen und Leerzeichen sichtbar. Die Aufzeichnung stammt aus CA-Clipper Tools 3.0 US/Kanada. [Originalhandbuch zu TABEXPAND](https://harbour.github.io/ng/tools1-3/ng5c415.html) · [Originalhandbuch zu TABPACK](https://harbour.github.io/ng/tools1-3/ng5ca4e.html)

```sh
python referenz/programm.py --dos fall41
```
