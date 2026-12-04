# Fall 143 · FAT-Laufwerksbezeichnungen und Sektorprüfsummen

[English](README.md)

Der Test legt für DOS und Plypper jeweils eine leere FAT12-Diskette mit 1,44 MiB an. Er setzt, ersetzt, sucht und löscht eine Kennung. Der Vergleich umfasst alle 46 Ausgabezeilen und die zuletzt gespeicherten Kennungen im Bootsektor und im Stammverzeichnis einschließlich des Volume-Attributs. Markante Testdaten in unzugeordneten Sektoren machen Abweichungen beim Prüfsummenbereich sichtbar.

Auf dieser DOSBox-X-Diskette schreibt CT53 die angeforderte Kennung und gibt `.F.` zurück. Direkt danach meldet `ERRORCODE(.T.)` den Wert 6. Auch bei `CSETSAFETY(.T.)` ersetzt der Aufruf eine vorhandene Kennung. `FILESEEK("A:\*.*", 8)` liest sie zurück. Die kurze Kennung `HELLO` erscheint beispielsweise als `"HELLO   ."`. Eine Anforderung mit Platzhalter erhält die bestehende Kennung. `VOLUME("A:")` löscht sie.

`DISKCHECK("A", n)` summiert die aufeinanderfolgenden Little-Endian-Wörter der ersten `n` Sektoren abwechselnd in zwei 16-Bit-Summen. Die Obergrenze entspricht der Größe des Datenbereichs in Sektoren, hier 2.847. Eine Null oder das Weglassen des Parameters wählt diese Obergrenze. Der geprüfte Bereich beginnt am Bootsektor. Der letzte gültige Wert und der nächsthöhere Sektor werden mit DOS verglichen. `DISKSPEED("A")` liefert auf dem Referenzabbild 0. Das Abbildprofil umfasst keine Geschwindigkeitsmessung eines physischen Laufwerks im Vergleich zum XT.

### Ein eigenes Abbild verwenden

`PLYPPER_FAT_A` weist dem Laufwerk A für die Tools-Funktionen den absoluten Pfad einer Abbilddatei zu. Für andere Laufwerksbuchstaben gilt die entsprechende Variable, beispielsweise `PLYPPER_FAT_B`. In `VOLUME()`, `DISKCHECK()`, den Laufwerksabfragen und der Kennungssuche den zugewiesenen Buchstaben angeben. Plypper unterstützt reguläre Dateien mit unpartitioniertem FAT12- oder FAT16-Dateisystem und festem Stammverzeichnis. Änderungen an der Kennung werden im beschreibbaren Abbild gespeichert. Schreibgeschützte und ungültige Abbilder behalten ihren Inhalt. Gewöhnliche Hostverzeichnisse haben keine FAT-Kennung. Die Zuordnung gilt für die Volume-Metadaten und Sektorprüfsummen der Tools. PRGs, DBFs und reguläre Dateioperationen verwenden die Hostpfade.

```sh
python3 referenz/programm.py fall143
python3 referenz/programm.py --dos fall143
```

[Referenz der Tools 3](../../../docs/referenz/clipper-tools.de.md)
