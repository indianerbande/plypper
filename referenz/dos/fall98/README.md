# Fall 98 – DBF-Transfer zwischen DBFNTX und DBFCDX

[English](README.en.md)

Das Programm setzt Textmemos beim Export und Import zwischen DBT und FPT um. Ein Memo enthält 601 Zeichen und endet mit einem CP437-Zeichen. Der Lesevergleich öffnet die Dateien beider Laufzeiten und prüft auch den strukturellen CDX-Index. Ein begrenzter Selbstimport mit `NEXT 1` läuft bei gemeinsam geöffneter Tabelle.

Die Fehlerfälle vergleichen CA-Clipper-Fehlerobjekte für eine fehlende Quelle, ein geöffnetes Ziel, unterschiedliche Typen gleichnamiger Felder und eine fehlende Arbeitsfläche. Eine Tabelle ohne passende Felder führt zu einem leeren neuen Datensatz.

```sh
python referenz/programm.py fall98
python referenz/programm.py --dos fall98
```
