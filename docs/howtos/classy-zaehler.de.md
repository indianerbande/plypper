# Mit Class(y) einen Zähler und eine Unterklasse bauen

[English](classy-zaehler.md)

Der normale Zähler addiert eine Schrittweite. Der schnelle Zähler zählt mit der doppelten Schrittweite. Beide verwenden dasselbe geerbte Feld und halten pro Instanz ihren eigenen Stand. [Hauptprogramm](../../beispiele/classy/main.prg) · [Basisklasse](../../beispiele/classy/zaehler.prg) · [Unterklasse](../../beispiele/classy/schnell.prg)

```sh
python -m plypper compile -w -o classy.ply beispiele/classy/main.prg beispiele/classy/zaehler.prg beispiele/classy/schnell.prg
python -m plypper run classy.ply
```

```text
Normal: 13
Schnell: 26
Normal bleibt: 13
Schnell ist Zaehler: .T.
Ohne Init: U
Per Referenz: 26
```

## Die Instanz initialisieren

Das Klassenmodul bindet `CLASS(Y).CH` ein. Die Deklaration `CREATE CLASS Zaehler` erzeugt die Klassenfunktion `Zaehler()`. `Zaehler():New(10)` ruft `Init(10)` auf. Die Methode setzt `::nStand` und gibt mit `RETURN Self` die initialisierte Instanz zurück. Bei `BasicNew()` bleibt `nStand` zunächst `NIL`. `ValType()` zeigt dafür `U` an.

`EXPORT:` erlaubt anderen Routinen den Zugriff auf die folgenden Mitglieder. Der Zusatz `READONLY` macht `nStand` von außen lesbar und beschränkt Schreibzugriffe auf den zulässigen Klassenkontext. Die Methode `Schritt()` ändert den Stand im eigenen Objekt.

## Die Basismethode wiederverwenden

```clipper
METHOD Schritt(nAnzahl)
RETURN ::Super:Schritt(2 * nAnzahl)
```

`Schnellzaehler` erbt über `FROM Zaehler`. Die neue Methode verdoppelt das Argument und ruft die geerbte Methode am selben Objekt auf. `oSchnell:Perform("schritt", 3)` wählt dieselbe Nachricht anhand eines Textes. `IsKindOf(Zaehler())` erkennt die Vererbung.

`oSchnell:Kopiere(@nKopie)` reicht die lokale Variable per Referenz in die geerbte Methode. Die Methode weist ihren Parameter zu und aktualisiert so die Variable des Aufrufers. Probier anschließend eine zweite schnelle Instanz mit Startwert 0 aus. Der bereits berechnete Stand 26 bleibt bei der ersten Instanz. [Class(y)-Referenz](../referenz/classy.de.md)

## Klassenvariablen für einen gemeinsamen Zähler verwenden

Im [Inventarbeispiel](../../beispiele/classy/inventar.prg) zählt jede Klasse ihre eigenen Instanzen. `CLASS VAR nAnzahl` gehört zum Klassenobjekt. `CLASS METHOD InitClass` meldet die Methode an, welche den Ausgangswert beim ersten Aufbau der Klasse setzt. Die Instanzmethode `Init` erhöht diesen Wert über `::Class:nAnzahl`. So zählt die Basisklasse zwei Fundstücke und die abgeleitete Klasse ein Archivstück.

```sh
python -m plypper compile -w -o inventar.ply beispiele/classy/inventar.prg
python -m plypper run inventar.ply
```

```text
Funde: 2
Archiv: 1
Zweiter Fund: Diskette
```

Das Namensfeld `cName` gehört zur einzelnen Instanz. Vor `RETURN Self` legt `Init` sowohl den Namen des Objekts ab als auch den Zählerstand seiner Klasse fest. Falls alle Unterklassen wirklich dieselbe Belegung verwenden sollen, beschreibt die [Klassenreferenz](../referenz/classy.de.md#klassenvariablen-und-metaklassen) die Option `SHARED` und ihre DOS-Abweichung.
