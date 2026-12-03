# Fall 99 – SuperClass-Kern

[English](README.md)

Zwei Instanzen halten getrennte Feldwerte. Interne Methoden können geschützte
und schreibgeschützte Felder ändern. Unzulässige Zugriffe auf diese Felder
liefern im geprüften Profil `"protected"`. Das Programm prüft Methoden mit
mehreren Argumenten und Referenzparametern, den Aufruf einer Basismethode über
einen gespeicherten `SuperBlock()` und den Vorrang der später übernommenen
Oberklasse. Es prüft auch umbenannte und entfernte Mitglieder. Bei
`OClone()` bleiben die Feldzuweisungen unabhängig und enthaltene Arrays
bleiben gemeinsam referenziert.

Der Test prüft außerdem geschützte und private Methoden auf derselben
konkreten Klasse, Feldzugriffe über Klassengrenzen, Klassenkennungen,
`SuperBlock()` mit und ohne Rückfallwert und den Fehler eines direkten
`ChyDone()`-Aufrufs. [Abbruch bei unzulässigem Methodenaufruf](../fall114/README.de.md)

```sh
python referenz/programm.py fall99
SUPERCLASS_ROOT=/pfad/zur/installation python referenz/programm.py --dos fall99
```

Für den DOS-Lauf enthält der Installationsordner `BIN/CLIPPER.EXE`,
`ETC/BLINKER.EXE`, die Clipper-Standardbibliotheken und `SUPERCLS.LIB`
unter `LIB`. Ohne `SUPERCLASS_ROOT` sucht der Runner in
`referenz/dos/.lokal/superclass`. Den Pfad zu DOSBox-X kann man mit
`--emulator` setzen. Der Installationsordner wird schreibgeschützt eingehängt.
Der portable Vergleich verwendet die aufgezeichneten DOS-Ergebnisse.
