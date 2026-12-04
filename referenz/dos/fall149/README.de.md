# Fall 149 · Pfadfunktionen und Typumwandlung in OOP.LIB

[English](README.md)

Das Prüfprogramm vergleicht 335 Ausgabezeilen, die Compilerdiagnosen und den Programmstatus mit CA-Clipper. Die Blinker-Map ordnet alle fünf Funktionen dem Modul `OOP` zu. Die beiden Schreibweisen `DelExtension()` und `DelExtensi()` rufen denselben Export auf. [Prüfprogramm](CHECK.PRG) · [DOS-Ausgabe in CP437](erwartet/RESULT.TXT)

| Funktion | Verhalten der DOS-Bibliothek |
| --- | --- |
| `DelPath(c)` | Liefert den Text nach dem letzten Backslash. Bei `C:lager.dbf` bleibt die Laufwerksangabe erhalten. Ein Backslash am Ende ergibt eine leere Zeichenfolge. |
| `DelExtension(c)` | Entfernt den letzten Punkt und alles dahinter. Aus `a.b\lager` wird `a`, aus `a.b.c` wird `a.b`. |
| `DelLastDir(@c)` | Bei mindestens zwei Backslashes bleibt der Text bis einschließlich des vorletzten stehen. Bei genau einem bleibt der ganze Pfad erhalten, ohne Backslash ist das Ergebnis leer. Ein per Referenz übergebener Text enthält anschließend das Ergebnis. |
| `Cvt2Char(x)` | Erhält Leerzeichen in Texten. Zahlen verwenden die Clipper-Ausgabebreite und Dezimalstellen, Datumswerte das eingestellte Format. Logische Werte ergeben `YES` oder `NO`, Arrays `{ARRAY!}`, Codeblöcke `{CODEBLOCK!}`, Objekte `{OBJECT!}` und `NIL` eine leere Zeichenfolge. |
| `Cvt2Num(x)` | Liest bei Text und DBF-Memos das numerische Präfix nach den Regeln von `VAL()`. Zahlen behalten ihren Wert, `.T.` ergibt 1, alle anderen geprüften Typen ergeben 0. |

Der Fall prüft außerdem CP437-Dateinamen, UNC-Pfade, Vorwärtsschrägstriche, fehlende Argumente und Fehlerblöcke mit Abbruch und Ersatzwert. Ein direkt gelesenes DBF-Memo hat Typ `M`. Bei `DelLastDir()` wird dessen Inhalt als Text zurückgegeben, auch wenn er Backslashes enthält. Die Eingabeparameter und Rückgaben werden getrennt protokolliert.

Den gespeicherten Vergleich startet `python3 referenz/programm.py fall149`. Für einen neuen DOS-Lauf `OOP_ROOT` wie in Fall 148 setzen und `python3 referenz/programm.py --dos fall149` ausführen. [Referenzumgebung](../fall148/README.de.md)
