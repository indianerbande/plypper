# Mit SuperClass ein Konto und eine Bonusklasse bauen

[English](superclass-konto.md)

Das Beispiel enthält ein Konto mit einem von außen lesbaren Saldo, eine davon abgeleitete Bonusvariante und eine Kopie. Es verwendet die SuperClass-Laufzeitfunktionen von Plypper und läuft direkt aus dem öffentlichen Checkout. [Vollständiger Quelltext](../../beispiele/superclass/main.prg)

```sh
python -m plypper compile -w -o superclass.ply beispiele/superclass/main.prg
python -m plypper run superclass.ply
```

```text
Konto: 13
Bonus: 24
Schreibversuch: protected
Original: 13
Kopie: 14
```

## Eine Klasse definieren und Instanzen erzeugen

1. `Konto()` hält die Definition in `STATIC hKlasse`. Beim ersten Aufruf öffnet `ChyClassDef("Konto")` die Definition.
2. `ChyVarType("R")` markiert die folgenden Felder als schreibgeschützt. `ChyInstName("nStand")` legt das Feld an.
3. `ChyMethod()` registriert `Init` und `Buchen` als Nachrichten. Das Objekt steht im Block an erster Stelle. Der Block reicht es zusammen mit den Nachrichtenargumenten an die eigentliche Funktion weiter.
4. `NewClassDef("Konto")` schließt die Definition ab. `NewObject(hKlasse)` erzeugt bei jedem Aufruf ein Objekt mit eigenen Feldwerten. `Konto():Init(10)` setzt den Anfangsstand.

## Erben, die Basismethode aufrufen und klonen

`ChyInherit(Konto())` übernimmt die Mitglieder der Basisklasse. Die Bonusklasse registriert `Buchen` erneut und ersetzt damit die geerbte Nachricht. `SuperBlock("Konto", "Buchen", @bBasis)` holt den ursprünglichen Methodenblock. `Eval(bBasis, self, nBetrag + 1)` führt ihn auf dem aktuellen Objekt aus. Das Konto mit Startwert 20 erhält bei einer Buchung über 3 dadurch den Stand 24.

`OClone(oKonto)` kopiert die Feldbelegungen. Eine spätere Änderung des numerischen Feldes wirkt nur auf die Kopie. Arrays in Feldern bleiben gemeinsam referenziert.

Für ein bestehendes Projekt mit `#include "SUPERCLS.CH"` füge den Ordner deiner lokalen SuperClass-Installation mit `-I` oder über `build.includeDirectories` hinzu. [Headerbefehle und Laufzeitreferenz](../referenz/superclass.de.md) · [Projektdatei](../formate.de.md#projektdatei)

## Geerbte Mitglieder anpassen und Werte per Referenz ändern

Im [Gepäckbeispiel](../../beispiele/superclass/gepaeck.prg) übernimmt `Fracht()` die Definition von `Gepaeck()`. Die Frachtklasse benennt das Gewichtsfeld und die Nachricht für die Kategorie um und entfernt das Etikett. Der neue Methodenblock für `Reserve` greift auf `self:nFrachtgewicht` zu. Die geerbte Methode `Abziehen` wird entfernt, weil ihr Block den früheren Feldnamen erwartet.

```sh
python -m plypper compile -w -o gepaeck.ply beispiele/superclass/gepaeck.prg
python -m plypper run gepaeck.ply
```

```text
Frei: 11
Frei nach Fracht: 4
Frachtart: Transportgut
```

`oFracht:Reserve(@nFrei)` bindet die Variable des Aufrufers an den Blockparameter `nRest`. Der Block gibt sie mit einem weiteren `@nRest` an `PlatzAbziehen()` weiter. Die Zuweisung dort ändert damit dieselbe Variable. `ChyRenameInst()` und `ChyRenameMeth()` ändern die Mitgliedsnamen der gerade definierten Klasse. Blocks, die den früheren Namen ausdrücklich verwenden, müssen angepasst oder ersetzt werden.
