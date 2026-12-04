# Fall 187 · DIOCLIP5 · Druckerauswahl und vollständiger Druckauftrag

[English](README.md)

Die Probe legt eine Druckertabelle mit zwei Einträgen und dem Fax-/Telex-Index auf dem Standardkennzeichen an. Sie druckt zwei Seiten auf dem Standarddrucker, bricht danach eine interaktive Auswahl mit Escape ab und startet schließlich einen Auftrag für den zweiten Drucker. `SetPrint()` übernimmt Initialisierung, Zeichendichte, Fettdruck und Reset. `S_Header()` läuft mit und ohne Titel. Das Datum im Kopf ist in beiden Laufzeiten auf den 29. Februar 1996 eingestellt. [Prüfprogramm](CHECK.PRG) · [Ergebnis](erwartet/RESULT.TXT)

Verglichen werden die Rückgabewerte, der Arbeitsbereich, Gerät, Seitenzähler und Druckposition sowie 4.000 VGA-Bildschirmbytes und 199 Druckbytes. Die zweite Druckdatei beginnt mit Form Feed und Wagenrücklauf, weil die Ausgabe nach dem Wechsel der Druckdatei auf eine frühere Zeile springt. [Bildschirm](erwartet/PRINT.BIN) · [Standarddrucker](erwartet/OUTPUT.PRN) · [Zweiter Drucker](erwartet/CHOICE.PRN)

Der frische DOS-Lauf extrahiert das originale `DIOPRINT.OBJ` aus `DIOCLIP5.LIB`. Für CA-Clipper 5.3 übersetzt er die 41 älteren `PRow()`- und `PCol()`-Opcodes in `SetPrint()` und `S_Header()` und aktualisiert die betroffenen OMF-Prüfsummen in der temporären Objektkopie. Blinker bindet diese Kopie zusammen mit der Originalbibliothek ein. Der Runner prüft den SHA-256-Wert des Objekts, bevor er die bekannten Adressen übersetzt. [Referenzcode](../dio_print_reference.py) · [Linkplan](programm.lnk)

```sh
python3 referenz/programm.py fall187
python3 referenz/programm.py --dos fall187
```

Der erste Befehl vergleicht mit den gespeicherten DOS-Ergebnissen. Beide Befehle verwenden zum Bauen des Plypper-Programms die lokalen WCL-Quellen. Der frische Lauf benötigt zusätzlich das Originalarchiv und die DOS-Werkzeuge. [Einrichtung](../../../docs/referenz/dioclip5.de.md)
