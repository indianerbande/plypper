# Fall 53 – Dateiprüfsummen und Kopierzustand

[English](README.en.md)

Der FAT12-Lauf vergleicht `FILECHECK()` und `CHECKSUM()` bei leeren
und binären Daten, kleinen und langen Dateien sowie bei einem Platzhalter.
Die Probe über 64 KiB prüft auch den Überlauf des Längenfelds der
Dateiprüfsumme. Die Kopierfunktionen prüfen, ob Zeitstempel übernommen
werden und wann ein Kopiervorgang abgeschlossen ist.

In einer zusätzlichen Originalmessung füllte `FILECOPY(..., .T.)` eine
160-KiB-Diskette mit 160.256 Bytes. `FILECCONT()` schrieb die
fehlenden 31.744 Bytes auf den zweiten Datenträger. Der Python-Zusatztest
simuliert die gemessene Kapazitätsgrenze und vergleicht beide
Dateiabschnitte vollständig mit der Eingabe. Die belegte Kapazität des
Hostlaufwerks spielt dabei keine Rolle.

```sh
python3 referenz/programm.py fall53
python3 referenz/programm.py --dos fall53
python3 -m unittest discover -s tests -p test_tools_copy.py
```
