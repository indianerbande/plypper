# Fall 02 – DBF und NTX

[English](README.en.md)

Am 21. November 2026 mit CA-Clipper 5.3 Intl. und dem mitgelieferten Blinker unter DOSBox-X gemessen. `MAKE.PRG` legt `ITEMS.DBF` mit `CODE C(40)` und `PAYLOAD N(5,0)` an, fügt 44 Zeilen in unsortierter Reihenfolge ein und erzeugt `ITEMS.NTX` mit `INDEX ON CODE TO ITEMS`. `READ.PRG` öffnet das vorhandene Dateipaar zum Lesen und schreibt den Bericht mit DOS-Zeilenenden in `RESULT.TXT`.

| Prüfung | Ergebnis |
| --- | --- |
| `SEEK "ALFA"` | `FOUND() == .T.`. Datensatz 2 mit Nutzwert 101. |
| `DbSkip(1)` danach | Datensatz 4 mit demselben Schlüssel und Nutzwert 103. `FOUND() == .F.`. |
| `SEEK "AL"` | Präfix trifft den ersten `ALFA`-Eintrag. |
| `SEEK "OMEGA"` | `FOUND() == .F.`, `EOF() == .T.`, `RECNO() == 45`. |
| `DbSeek("BETA", .T.)` | `FOUND() == .F.`, `EOF() == .F.`. Der Cursor steht auf `DELTA` in Datensatz 6. |
| Indexreihenfolge | `ALFA`, `ALFA`, `ALFAZ`, `DELTA`, `ITEM01` bis `ITEM36`, `MIKE`, `MIKE`, `ZEBRA`, `ÄRGER`. |

## Dateiaustausch

Vom Projektstamm aus `python3 referenz/fall02.py` aufrufen. Der Test baut die PRGs für beide Systeme und führt vier voneinander getrennte Läufe aus.

| Erzeugt von | Gelesen von | Ausgabe |
| --- | --- | --- |
| Clipper unter DOS | Clipper unter DOS | 939 Bytes wie in der aufgezeichneten Referenz |
| plypper | plypper | Alle 939 Bytes stimmen überein |
| plypper | Clipper unter DOS | Alle 939 Bytes stimmen überein |
| Clipper unter DOS | plypper | Alle 939 Bytes stimmen überein |

Die Kreuzläufe bekommen jeweils eine Kopie des unveränderten Dateipaars und verwenden den vorhandenen Index. Die Abnahme vergleicht auch die Dateiprüfsummen vor und nach den Lesevorgängen und die Compilerdiagnose `C1003` für `CODE`. Die [Originaldateien und -protokolle](erwartet) sind als Messgrundlage abgelegt. Der Test legt seine eigenen Dateien unter `referenz/dos/.lokal/laeufe/` ab.

## Formatprofil

Die beiden NTX-Dateien waren in diesem Lauf mit 5 120 Bytes identisch. Der Index hat die Signatur `0x0006`, 1 024-Byte-Seiten, drei Blattseiten und eine Wurzelseite mit zwei Schlüsseln. Beim Lesen traversiert plypper die Kindseiten und prüft die gespeicherten Schlüssel und Datensatznummern gegen die DBF. Bei gleichen Schlüsseln folgt die Reihenfolge im gemessenen Profil aufsteigenden physischen Datensatznummern. [NTX-Header als zusätzlicher Formatbeleg](https://github.com/harbour/core/blob/master/include/hbrddntx.h)

Die DBF-Dateien haben beide 2 123 Bytes. Die Datensätze und die EOF-Markierung stimmen bytegenau überein. Unterschiede liegen in reservierten Bytes der Feldbeschreibungen, die plypper beim Anlegen mit null initialisiert.

Die Unterstützung umfasst Codepage 437, `C`- und ganzzahlige `N`-Felder und einen vollständigen, aufsteigenden, nicht eindeutigen NTX-Index auf einem einzelnen Zeichenfeld. Datensätze werden in einem exklusiven Arbeitsbereich vor dem Indexaufbau geschrieben.
