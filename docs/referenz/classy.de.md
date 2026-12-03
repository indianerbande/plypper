# Class(y) 2.4b

[English](classy.md)

`#include "CLASS(Y).CH"` aktiviert die Klassensyntax für das aktuelle PRG-Modul. Der Header gehört zur Toolchain. Beim direkten Build steht das Modul mit dem Programmeinstieg zuerst. [Zählerbeispiel](../howtos/classy-zaehler.de.md)

Bindet dasselbe Modul zusätzlich `SUPERCLS.CH` ein, meldet der Compiler `R2001`. [Klassenprofile](../clipper-syntax.de.md#unterstützte-profile)

## Klassen und Mitglieder deklarieren

| Syntax | Bedeutung |
| --- | --- |
| `CREATE CLASS Name [FROM Basis1, Basis2] [METACLASS Meta] [STATIC] [FUNCTION Fabrik]` | Beginnt die Deklaration. `INHERIT` ist alternativ zu `FROM` möglich. Ohne `FUNCTION` erhält die Fabrik den Klassennamen. `STATIC` bindet die Fabrik an das Modul. |
| `END CLASS` | Schließt die Deklaration. Die zugehörigen Methodenrümpfe folgen außerhalb dieses Blocks. |
| `VAR Feld1, Feld2 [READONLY]` | Deklariert Instanzvariablen mit Anfangswert `NIL`. `RO` steht ebenfalls für `READONLY`. Die Klausel gilt für alle Felder der Deklaration. |
| `CLASS VAR Feld [READONLY] [SHARED]` | Deklariert einen Wert auf Klassenebene. Ohne `SHARED` erhält jede Unterklasse für die geerbte Variable eine eigene Belegung. |
| `METHOD Name1, Name2` | Meldet Instanzmethoden an. Der Methodenrumpf hat denselben Namen wie die Nachricht. |
| `CLASS METHOD Name1, Name2` | Meldet Methoden an, deren Empfänger das Klassenobjekt ist. |
| `HIDDEN:` | Macht folgende Mitglieder nur im definierenden Klassenkontext sichtbar. Die Deklaration beginnt mit dieser Sichtbarkeit. |
| `PROTECTED:` | Gibt folgende Mitglieder für die definierende Klasse und davon abgeleitete Klassen frei. |
| `EXPORT:`, `VISIBLE:` | Macht folgende Mitglieder öffentlich. |
| `METHOD Name([Parameter, …])` | Beginnt eine deklarierte Instanz- oder Klassenmethode. Die Deklaration legt die Art der Methode fest. |
| `METHOD Name(…), (Ausdruck, …)` | Ruft die gleichnamige Basismethode vor dem Methodenrumpf auf. Mit `, BasisMethode(…)` lässt sich ihr Name angeben. |

Ein öffentliches `READONLY`-Feld ist von außen lesbar. Die definierende Klasse und ihre Unterklassen dürfen es beschreiben. Bei `PROTECTED: VAR … READONLY` ist der Schreibzugriff auf die definierende Klasse beschränkt. `HIDDEN: VAR … READONLY` sperrt auch im Besitzer den Schreibzugriff. Schreibverletzungen gehen als `CLASS(Y)`-Fehler an `ERRORBLOCK()`. [Sichtbarkeit und READONLY](../../referenz/dos/fall84/README.de.md)

## Objekte erzeugen und Nachrichten senden

| Aufruf | Ergebnis und Verhalten |
| --- | --- |
| `Klasse()` | Gibt das Klassenobjekt zurück. `InitClass()` wird bei dessen erstem Aufbau ausgeführt, sofern implementiert bzw. geerbt. |
| `Klasse():New([Arg, …])` | Erzeugt eine Instanz. Ist `Init()` vorhanden, erhält der Aufrufer dessen Rückgabewert. Gib aus einem Initialisierer `Self` zurück, wenn `New()` das Objekt liefern soll. |
| `Klasse():BasicNew()` | Erzeugt eine Instanz, deren Felder noch `NIL` sind. Der Aufruf überspringt `Init()`. |
| `oObjekt:Feld`, `oObjekt:Feld := xWert` | Liest oder schreibt ein Feld abhängig von seiner Sichtbarkeit. |
| `oObjekt:Methode([Arg, …])` | Sendet eine Nachricht. Ein `@Arg` kann die Variable des Aufrufers an die Methode binden. |
| `Self`, `::Feld`, `::Methode(…)` | `Self` bezeichnet den Empfänger. `::` ist die Kurzform für eine Nachricht an ihn. |
| `oObjekt:Class`, `oObjekt:ClassName` | Liefern das Klassenobjekt bzw. den Namen der Klasse. |
| `oObjekt:IsKindOf(oKlasse)` | Liefert `.T.`, wenn die Instanz zur übergebenen Klasse gehört oder von ihr erbt. |
| `oObjekt:Perform(cNachricht [, Arg, …])` | Sucht die Nachricht dynamisch und gibt das Ergebnis zurück. Der Name ist unabhängig von der Groß- und Kleinschreibung. |
| `::Super:Methode(…)` | Sucht die Nachricht ab der ersten direkten Basisklasse. Der Empfänger bleibt dasselbe Objekt. |
| `::Basisname:Methode(…)` | Wählt bei Mehrfachvererbung den Suchzweig über die benannte Basisklasse. |
| `::Class:Feld` | Greift aus einer Instanzmethode auf die Klassenvariable zu. |

Bei Mehrfachvererbung entscheidet die Reihenfolge der Basisklassen über die Methodensuche. Der explizite Basisname macht die Wahl im Aufruf sichtbar. [Instanznachrichten](../../referenz/dos/fall60/README.de.md) · [Klassenvariablen](../../referenz/dos/fall61/README.de.md) · [Mehrfachvererbung](../../referenz/dos/fall62/README.de.md) · [Automatische Basisaufrufe](../../referenz/dos/fall85/README.de.md)

## Klassenvariablen und Metaklassen

Plypper hält eine `SHARED`-Variable bei der deklarierenden Klasse und teilt ihren Wert mit den Unterklassen. Im aufgezeichneten DOS-Vergleich blieb der Wert trotz Zuweisung `NIL`. `METACLASS Name` bindet zusätzliche Instanzfelder und Instanzmethoden der Metaklasse an das Klassenobjekt. [SHARED](../../referenz/dos/fall63/README.de.md) · [METACLASS](../../referenz/dos/fall65/README.de.md)

Explizite Nachrichtenaliasse und Weiterleitungen wie `MESSAGE … IS` oder `MESSAGE … TO`, abstrakte Nachrichtendeklarationen, `@:` und skalare Klassen gehören noch zu den offenen Profilen. Dasselbe gilt für die Vererbung von Clipper-Systemklassen wie `Get`. [Kompatibilitätsübersicht](../clipper-syntax.de.md#classy-24b)
