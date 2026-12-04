# Fall 138 — Tastatureingabe mit Clipper Tools

[English](README.md)

Das Programm prüft 87 Ausgabezeilen und die beim Beenden geschriebene binäre Quit-Datei gegen Clipper 5.3 und CT 3.0b. [Fall 142](../fall142/README.de.md) läuft separat, weil CT.CH die Tastencodierung für das gesamte Programm umschaltet.

| Funktion | Im DOS-Lauf beobachtetes Verhalten |
| --- | --- |
| BIOS-Eingabe | `KBDEMULATE()` nimmt 15 Wörter auf und meldet die Anzahl der überzähligen Wörter. Auf das Zeichenbyte folgt jeweils das Scanbyte. `SCANKEY()` liest ein unübersetztes BIOS-Wort. |
| Übersetzung | `SETKXLAT()` ersetzt einen Tastencode oder sperrt ihn mit −1. `GETKXTAB()` sichert Paare aus zwei Little-Endian-Wörtern. `SETKXTAB()` übernimmt vollständige Paare und verwirft ein unvollständiges Paar am Ende. |
| Verlauf | Übersetzte BIOS-Eingaben erscheinen in `KEYREAD()`. Per `KEYSEND()` eingespeiste Tasten umgehen Übersetzung und Verlauf. `DSETQFILE(.T.)` schreibt den Verlauf bei regulärem Programmende unter dem mit `SETQNAME()` gewählten Namen. |
| Zeitgesteuerte Eingabe | `KEYSEC()` verwendet Sekunden oder bei negativem Wert DOS-Ticks. `KEYTIME()` verwendet die lokale Uhrzeit. Drei fällige Tastendrücke bleiben während `MILLISEC()` erhalten. Ein Timer kann auch `GETINPUT()` abschließen. Beim geprüften `INKEYTRAP()` liefern `LASTKFUNC()`, `LASTKPROC()` und `LASTKLINE()` die Werte KEYSEC, INKEYTRAP und Zeile null. |
| Rückrufe | `TRAPANYKEY()` kann ein BIOS-Wort abfangen. `TRAPINPUT()` beobachtet eine Eingabeanforderung, `TRAPSHIFT()` den Wechsel eines ausgewählten Statusbits. Die Registrierung liefert den früheren Prozedurnamen. Ein leerer Aufruf entfernt die Registrierung. |
| Tastaturstatus | `KSETINS()`, `KSETNUM()` und `KSETCAPS()` setzen die virtuellen Statusbits. `KBDSTAT()` liest die Bitmaske und `SHOWKEY()` zeigt die gewählten Statustexte an. |

Plypper bildet die erweiterte DOS-Tastatur des Referenzlaufs ab. Emulierte BIOS-Wörter enthalten den exakten Scancode. Das Host-Terminal liefert bereits dekodierte Tasten. Welche physischen Tasten und seitenspezifischen Modifikatoren sich unterscheiden lassen, hängt vom Eingabeprotokoll ab. Tastatur-LEDs, physische Wiederholrate und Tonhöhe bestimmt der Host. CTKBD.CH liefert die Statusbits, CTSCAN.CH die gepackten Tastenkonstanten. Bei `GETINPUT()` sieht der Rückruf Eingabemodus 9, nach dem Aufruf gilt wieder null. Schalter und Rückrufe gelten für das laufende Programm. Ein separater Test prüft den Wecker der Host-Uhr über Mitternacht. DOSBox-X nahm die gleichen Weckereinstellungen an und lieferte während der gemessenen Wartezeit keinen RTC-Interrupt. Der von `DSETWINDOW()` abgefragte externe DOS-Video-Interrupt ist in diesem Fall inaktiv.

```sh
python3 referenz/programm.py fall138
python3 referenz/programm.py --dos fall138
```
