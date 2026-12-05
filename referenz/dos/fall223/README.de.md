# Fall 223 · EXTEND.LIB · Verzeichnisse und Laufwerke

[English](README.md) · [Stand der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test prüft gemischt geschriebene und verschachtelte DOS-Pfade, den Wechsel des Arbeitsverzeichnisses, `CurDir()`, Fehlercodes bei Verzeichnisoperationen und die Laufwerksabfrage. `DiskSpace()` liefert für das erzeugte FAT12-Abbild exakt 1.457.664 freie Bytes. Das Original verwendet nur das niederwertige Byte der Laufwerksnummer. Bei einem ungültigen oder nicht lesbaren Laufwerk meldet es `BASE/2018`. `IsDisk()` prüft, ob das Laufwerk vorhanden ist. Die Abfrage kann auch für ein Laufwerk ohne Medium wahr sein.

Mit `PLYPPER_LIBRARY_PROFILE=extend` verwenden `DirChange()`, `DirRemove()` und `DiskChange()` das Verhalten der CA-Clipper-`EXTEND.LIB`. Ohne das Profil gelten für diese drei Namen die Clipper-Tools-Konventionen. Die übrigen Funktionen stehen direkt zur Verfügung.

`DiskChange()` wechselt Laufwerke über die Laufwerksbuchstaben des Hosts. Auf Hosts ohne Laufwerksbuchstaben liefert `DiskName()` eine leere Zeichenkette. Über `PLYPPER_FAT_A` und entsprechende Zuordnungen für andere Buchstaben lassen sich FAT-Abbilder mit `IsDisk()` und `DiskSpace()` abfragen. Der Vergleich prüft den Wechsel des Arbeitsverzeichnisses auf dem Testhost. Der Wechsel zwischen physischen Windows-Laufwerken ist in Plypper noch ungeprüft.

`python3 referenz/programm.py fall223` vergleicht mit den aufgezeichneten Ergebnissen. Mit `--dos` wird der Vergleich gegen das Original wiederholt.
