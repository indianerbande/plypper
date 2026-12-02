# Fall 80 – System und Laufwerke

[English](README.en.md)

Der Referenzlauf startet auf einem gemounteten Verzeichnis und legt zusätzlich ein FAT12-Abbild an. CA-Clipper prüft, ob das Abbild beschreibbar ist, wechselt auf das Laufwerk und danach zurück. Unter plypper werden Kapazität und Schreibbereitschaft des aktuellen Volumes geprüft. Der Vergleich verwendet Wertebereiche und prüft die Rückgabewerte bei ungültigen Laufwerksangaben. Ein separater Windows-Test hat den Wechsel zu einem temporär zugeordneten Laufwerk und einen relativen Dateizugriff bestätigt.

Unter Windows fragen `DISKREADY()` und `DISKREADYW()` das Volume über Windows ab. Auf Unix-Systemen beziehen sich Aufrufe ohne Laufwerksangabe auf das Dateisystem des Arbeitsverzeichnisses. `DISKNAME()` gibt dort eine leere Zeichenkette zurück. Im BIOS-Modus fragen `DISKREADY()` und `DISKREADYW()` unter Windows die Gerätemetadaten erkannter Diskettenlaufwerke ab. Bei A und B ist das auch der Standardmodus, sofern das Laufwerk keinem Festplatten- oder Netztyp zugeordnet ist. `DISKSTAT()` liefert den gemeinsamen Status der letzten BIOS-Bereitschaftsabfrage. DOS-Abfragen verändern diesen Status im geprüften Profil nicht. `VOLSERIAL()` liefert auf Unix-Systemen für ein erreichbares Volume ohne DOS-Seriennummer 0.

`FLOPPYTYPE()` meldet unter Windows den unterstützten Diskettenlaufwerkstyp. `DISKTYPE()` beschreibt das eingelegte Medium. Die Windows-Pfade für ein 1,44-MB-Laufwerk mit einer 720-KB-Diskette und für Schreibschutz werden mit simulierten Treiberantworten geprüft. Das FAT12-Abbild in DOSBox-X prüft den Originaltreiber.

`NUMDISKF()` und `NUMDISKH()` zählen Geräte, die dem Host als Diskettenlaufwerke bzw. physische Datenträger gemeldet werden. Die DOSBox-X-Referenz meldet für `NUMDISKH()` auch mit BIOS-Festplattenabbild den Wert −128. Der Vergleich prüft deshalb den Rückgabetyp. Der Windows-Test hat die Zählung zusätzlich mit WMI abgeglichen. Die Linux- und macOS-Zählpfade wurden hier nicht auf der jeweiligen Plattform ausgeführt.

`OSVER()` gibt die Haupt- und Nebenversion des Hostsystems im Clipper-Format zurück. `NUMFILES()` und `FILESMAX()` melden das Handle-Limit. `FILESFREE()` schätzt mit den von plypper verwalteten Handles den verbleibenden Platz. `SSETBREAK()` und `SSETVERIFY()` verwalten die Schalter pro Runtime. Der Host behält seine eigenen Einstellungen für Abbruchsignale und Schreibprüfung.

    python referenz/programm.py --dos fall80
