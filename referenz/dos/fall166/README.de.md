# Fall 166 · Gelinkte DIO-Module, GET und DBF

[English](README.md)

Das Programm bindet das gesamte DIO-Archiv ein. Im Einzelbenutzerlauf öffnet es eine DBF, fügt einen Satz an, sichert Feldwerte in einem Array, stellt sie wieder her und schreibt die geänderte Menge zurück. Der Test gibt 2 + 3 in DIOCalc ein, liest das Ergebnis aus dem Tastaturpuffer und öffnet den indizierten Satz in DIOEdit. Ein Callback zeichnet die Tabelle mit fixierter Spalte sowie Kopf- und Fußtrennlinien auf. Weitere Prüfungen führen durch GetChoice, einen über seinen Namen aufgerufenen Browse-Callback, die Prüfung von Druckereinstellungen und eine Tastatureingabe mit READ. Verglichen werden Feldstruktur, Datensätze, Bildschirmbytes sowie Typ und Wert der Rückgaben. Bei einem frischen DOS-Lauf prüft der Test außerdem die Blinker-Map. [CHECK.PRG](CHECK.PRG) · [RESULT.TXT](erwartet/RESULT.TXT) · [FORMS.BIN](erwartet/FORMS.BIN) · [SAMPLE.DBF](erwartet/SAMPLE.DBF)

Mit `python3 referenz/programm.py fall166` gegen die aufgezeichneten Ergebnisse prüfen. Für einen frischen DOS-Vergleich zusätzlich `--dos` angeben. [Voraussetzungen und Pfade](../../../docs/referenz/dio4cl53.de.md)
