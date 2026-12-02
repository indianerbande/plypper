# Plypper-Dokumentation

[English](README.en.md)

Neu bei Plypper? [Kompiliere und starte das Einstiegsprojekt](../README.md#erstes-projekt-ausführen). Die Rezepte unten arbeiten mit den Beispielen aus diesem Repository. Die Referenzen beschreiben das Verhalten der aktuellen Plypper-Toolchain.

| Bereich | Referenz | How-to |
| --- | --- | --- |
| CA-Clipper 5.3 | [Befehle](referenz/clipper-befehle.md) · [Funktionen](referenz/clipper-funktionen.md) | [Eine DBF anlegen, indizieren und exportieren](howtos/clipper-dbf.md) |
| Clipper Tools 3 | [Tools-Funktionen und Headerbefehle](referenz/clipper-tools.md) | [Teilenummern und Textfelder aufbereiten](howtos/tools-text.md) |
| Flipper 5.0 | [VGA-Grafik, Palette und Eingabe](referenz/flipper.md) | [Ein VGA-Muster zeichnen und mit Esc beenden](howtos/flipper-vga.md) |
| Class(y) 2.4b | [Klassen, Mitglieder und Nachrichten](referenz/classy.md) | [Einen Zähler mit Unterklasse schreiben](howtos/classy-zaehler.md) |
| SuperClass | [Headerbefehle und Laufzeitfunktionen](referenz/superclass.md) | [Ein Konto mit schreibgeschütztem Stand und Bonusklasse bauen](howtos/superclass-konto.md) |

## Bestehende Projekte

- [Kompatibilitätsprofile und bekannte Unterschiede](clipper-syntax.md)
- [PRG, CLP und Projektdateien, DBF-Dateiaustausch und Compilerdiagnosen](formate.md)
- [Textbildschirm, IDE und Grafikprotokoll](textbildschirm.md)
- [Zurück zu den Beispielen und Referenztests](../CONTRIBUTING.md)

Eckige Klammern in einer Syntaxangabe kennzeichnen optionale Teile. Das Zeichen `|` trennt Alternativen. Namen wie `cText`, `nZeile`, `lAktiv`, `dDatum`, `aWerte`, `bBlock`, `oObjekt` und `xWert` stehen für Argumente. `@Variable` übergibt eine Variable per Referenz. Die Befehls- und Funktionsnamen lassen sich in PRG-Quellen unabhängig von der Groß- und Kleinschreibung verwenden.

Ein verlinkter DOS-Fall belegt die dort gezeigte Variante. Die deutschen Beschreibungen und Beispiele hier sind für Plypper geschrieben. Die [DOS-Referenzumgebung](../referenz/dos/README.md) beschreibt, wie die Vergleiche entstehen.

## Projektlogo

Das offizielle Plypper-Logo besteht aus dem gestuften blauen P mit mintgrünem Block und dem Schriftzug Plypper. Die Originaldatei liegt hier im Repository. [Plypper-Logo als PNG](assets/plypper-logo.png)
