# Eine Artikeltabelle anlegen und exportieren

[English](clipper-dbf.md)

Das Beispiel legt zwei Artikel in einer DBF an, sucht einen Artikel über einen NTX-Index und exportiert Angebote in eine zweite DBF. Es verwendet den Standardtreiber DBFNTX. [Vollständiger Quelltext](../../beispiele/clipper/artikel.prg)

## Bauen und starten

Voraussetzung ist ein Checkout mit Python 3.10 oder neuer. Im Stammverzeichnis bauen. `run --artifact` startet die eigenständige Bytecode-Datei aus ihrem eigenen Ordner. Dort entstehen auch die DBF- und NTX-Dateien.

```sh
mkdir dbf-demo
python -m plypper compile -w -o dbf-demo/artikel.ply beispiele/clipper/artikel.prg
python -m plypper run --artifact dbf-demo/artikel.ply
```

Die Ausgabe enthält diese Zeilen.

```text
Diskette 2.50
Exportierte Artikel: 1
```

## Den Ablauf nachvollziehen

1. `DbCreate("ARTIKEL", aStruktur)` legt die Felder `NR`, `NAME` und `PREIS` an. Ein Feld wird als Array aus Name, Typ, Gesamtlänge und Anzahl der Dezimalstellen beschrieben.
2. `USE ARTIKEL EXCLUSIVE NEW` öffnet die Tabelle in einem eigenen Arbeitsbereich. `APPEND BLANK` fügt jeweils einen leeren Datensatz hinzu. `REPLACE` belegt seine Felder.
3. `INDEX ON NR TO ARTNR` erzeugt `ARTNR.NTX` und macht den Index zum Suchpfad. `SEEK 10` sucht die numerische Artikelnummer. `Found()` zeigt an, ob ein Treffer vorliegt.
4. `COPY TO ANGEBOT FIELDS NR, NAME, PREIS FOR PREIS < 10` legt eine DBF mit den ausgewählten Feldern und Datensätzen an. Nach dem Öffnen der Kopie liefert `LastRec()` hier die Anzahl ihrer Datensätze.

Setze den Grenzpreis im `COPY TO` auf `20` und baue in einem frischen Demoordner erneut. In der Zieldatei stehen anschließend beide Artikel. [Befehlsreferenz](../referenz/clipper-befehle.de.md#datenbank-und-arbeitsbereiche) · [DBF- und Textformate](../formate.de.md#dbf-importieren-und-exportieren)
