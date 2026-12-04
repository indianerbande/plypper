# Fall 167 · WCL-Verzeichniseinstellungen mit Escape

[English](README.md)

Beide Compiler übersetzen dasselbe unveränderte lokale WCL78.PRG. SayDef öffnet das Einstellungsfenster. GetsDef erhält während der Eingabe Escape und kehrt mit den ursprünglichen Verzeichnissen zurück. Der Test vergleicht Compilerdiagnosen, Fenstername und Position, Stapeltiefe und alle 4.000 Bytes jedes Bildschirms vor, während und nach dem Dialog. [CHECK.PRG](CHECK.PRG) · [RESULT.TXT](erwartet/RESULT.TXT) · [WCL.BIN](erwartet/WCL.BIN)

Mit `python3 referenz/programm.py fall167` gegen die aufgezeichneten Ergebnisse prüfen. Für einen frischen DOS-Vergleich zusätzlich `--dos` angeben. [Voraussetzungen und Pfade](../../../docs/referenz/dio4cl53.de.md)
