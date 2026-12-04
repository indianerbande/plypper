# Fall 146 · TPC-Dialoge, Großbuchstaben und Zeichensätze

[English](README.md)

Dasselbe Clipper-Programm prüft die installierte TPC.LIB und das TPC-Profil von Plypper. Die Referenz umfasst 311 Ergebniszeilen. Ein Clipper-Codeblock an `SETKEY()` liest Zeichen und Farbattribute aus den geöffneten Dialogen. Der Fall prüft außerdem den wiederhergestellten Bildschirm, die Cursorposition, die Rückgabewerte und die geladenen Zeichensatzdaten.

| Funktionen | Geprüftes Verhalten |
| --- | --- |
| `COLORDEF`, `MENUMASK`, `FLAGGE`, `SHADOWBOX` | Farbfolge, zentrierter Titel, Löschzeichen, vorübergehende und bleibende Meldungen, eigener Rahmen und Schattenattribut |
| `EINGABE`, `JANEIN`, `NACHFRAGE`, `GETPWD` | Eingabemaske für Großbuchstaben, Vorgabe und Abbruch, Auswahltasten, getrimmte Rückgabe und zehnstelliges Passwortfeld. Nach zwei eingegebenen Passwortzeichen enthält die Bildschirmprobe weiterhin Leerzeichen. |
| `WAITFORKEY`, `TASTE`, `FORUPDATE`, `SHOWERROR` | Tasteneingabe, Rückgabetypen, Aufrufername im Hinweis und markierter Bereich am unteren Bildschirmrand |
| `POPUP`, `POPUP2` | Auswahl, Abbruch, beide Animationsrichtungen, optionale Wiederherstellung sowie Text und Farbe des stehen gelassenen Menüs |
| `ASC2BIGSTR`, `DRAWCHAR` | Alle 256 CP437-Eingabebytes, Zeichenabstand, ausgelassene Koordinaten, leerer Text, Ausgabe am Bildschirmrand und Cursorposition |
| `SETTPCFONT` | Fehlende Zeichensatzdatei und Laden der zum Programm gehörenden `.FNT`-Datei in Bank 2 |

`ASC2BIGSTR(c)` liefert drei Zeichenketten mit je vier Bildschirmzellen. Der Zeichensatz der installierten Bibliothek enthält Ziffern, Großbuchstaben von A bis I, Leerzeichen, Unterstrich und das CP437-Byte 250. Für die übrigen Bytes erscheint ein rechteckiger Rahmen. Maßgeblich ist das erste Byte. `DRAWCHAR(nZeile,nSpalte,cText[,nAbstand])` lässt die Zellen zwischen den Zeichen unverändert. Der Standardabstand beträgt eine Zelle.

Der Fall bindet TPC.LIB mit dem Clipper-Terminal, CT und SuperClass. Beim zusätzlichen Laden von `CTGR.OBJ` blieb das DOSBox-X-Referenzprogramm im GET-Editor stehen. Der GET-Vergleich läuft deshalb mit dem Standardterminal, das den Bildschirm mit Leerzeichen füllt. [Fall 144 mit CTGR](../fall144/README.de.md) vergleicht den mit Punkten gefüllten Hintergrund und die Monochrompalette in Videomodus 7. Der Titel erhält das Attribut 112, der Innenbereich das Attribut 15.

Den gespeicherten Vergleich startet `python3 referenz/programm.py fall146`. Für einen neuen DOS-Lauf muss `TPC_ROOT` auf die installierte TPC-Werkzeugkette zeigen. Der Startbefehl erhält dann zusätzlich `--dos`.

[TPC.LIB-Referenz](../../../docs/referenz/tpc.de.md)
