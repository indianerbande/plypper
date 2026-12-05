# Fall 206 · BASECLS · Verschachtelte Menüboxen

[English](README.md) · [BASECLS-Referenz](../../../docs/referenz/basecls.de.md)

Eine Menüleiste öffnet zwei ineinander verschachtelte `BoxMenu`-Objekte, die mit `Prompt:SetAction()` verknüpft sind. Der Vergleich prüft die Elternverweise, `Level` und `Controller`. `BarMenu:Execute()` liefert den Aktionsblock des gewählten Eintrags, den das Programm anschließend ausführt.

Die erste Tastenfolge wählt einen Eintrag in der inneren Box. Im zweiten Durchlauf kehrt Escape erst zur äußeren Box zurück, in der die Kurzwahl `s` den zweiten Eintrag auswählt. Im dritten Durchlauf schließt Escape nacheinander die Box und die Menüauswahl. Pfeil runter überspringt den Trenner und wählt den zweiten Eintrag. Pfeil rechts öffnet die benachbarte Menübox. Sechs VGA-Textbilder vergleichen den Ausgangszustand und den Bildschirm nach jeder Rückkehr aus `Execute()`.

```sh
python3 referenz/programm.py fall206
python3 referenz/programm.py --dos fall206
```
