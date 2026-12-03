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

Fehlende Nachrichten melden `CLASS(Y)/20`. Zugriffsverletzungen melden `CLASS(Y)/41` für `HIDDEN` und `CLASS(Y)/42` für `PROTECTED`. Schreibzugriffe tragen im Operationsnamen einen Unterstrich vor dem Feldnamen. [Fehlerobjekte](../../referenz/dos/fall120/README.de.md)

## Objekte erzeugen und Nachrichten senden

| Aufruf | Ergebnis und Verhalten |
| --- | --- |
| `Klasse()` | Gibt das Klassenobjekt zurück. `InitClass()` wird bei dessen erstem Aufbau ausgeführt, sofern implementiert bzw. geerbt. |
| `Klasse():New([Arg, …])` | Erzeugt eine Instanz. Ist `Init()` vorhanden, erhält der Aufrufer dessen Rückgabewert. Gib aus einem Initialisierer `Self` zurück, wenn `New()` das Objekt liefern soll. |
| `Klasse():BasicNew()` | Erzeugt eine Instanz, deren Felder noch `NIL` sind. Der Aufruf überspringt `Init()`. |
| `oObjekt:Feld`, `oObjekt:Feld := xWert` | Liest oder schreibt ein Feld abhängig von seiner Sichtbarkeit. |
| `oObjekt:Methode([Arg, …])` | Sendet eine Nachricht. Ein `@Arg` kann die Variable des Aufrufers an die Methode binden. |
| `Self`, `::Feld`, `::Methode(…)` | `Self` bezeichnet den Empfänger. `::` ist die Kurzform für eine Nachricht an ihn. |
| `oObjekt:Class`, `oObjekt:ClassName`, `oObjekt:ClassH` | Liefern Klassenobjekt, Klassenname und numerische Klassenkennung. Die Kennung kann innerhalb eines Programmlaufs verglichen werden. |
| `oObjekt:IsKindOf(oKlasse)` | Liefert `.T.`, wenn die Instanz zur übergebenen Klasse gehört oder von ihr erbt. |
| `oObjekt:Perform(Nachricht [, Arg, …])` | Sucht die Nachricht dynamisch und gibt das Ergebnis zurück. Akzeptiert einen Namen als Zeichenfolge oder ein Symbolobjekt. |
| `::Super:Methode(…)` | Sucht die Nachricht ab der ersten direkten Basisklasse. Der Empfänger bleibt dasselbe Objekt. |
| `::Basisname:Methode(…)` | Wählt bei Mehrfachvererbung den Suchzweig über die benannte Basisklasse. |
| `::Class:Feld` | Greift aus einer Instanzmethode auf die Klassenvariable zu. |

Bei Mehrfachvererbung entscheidet die Reihenfolge der Basisklassen über die Methodensuche. Der explizite Basisname macht die Wahl im Aufruf sichtbar. [Instanznachrichten](../../referenz/dos/fall60/README.de.md) · [Klassenvariablen](../../referenz/dos/fall61/README.de.md) · [Mehrfachvererbung](../../referenz/dos/fall62/README.de.md) · [Automatische Basisaufrufe](../../referenz/dos/fall85/README.de.md)

## Klassenvariablen und Metaklassen

Bei neu übersetztem Bytecode liefert eine `SHARED`-Klassenvariable im geprüften Class(y)-2.4b-Profil auch nach der Zuweisung `NIL`. Älterer Plypper-Bytecode verwendet den gemeinsamen Speicherwert. `METACLASS Name` bindet zusätzliche Instanzfelder und Instanzmethoden der Metaklasse an das Klassenobjekt. [SHARED](../../referenz/dos/fall63/README.de.md) · [METACLASS](../../referenz/dos/fall65/README.de.md)

## Nachrichten umbenennen und weiterleiten

| Syntax | Wirkung |
| --- | --- |
| `[CLASS] MESSAGE Name METHOD Methode` | Verknüpft einen Nachrichtennamen mit einer gleich oder anders benannten Methode. |
| `[CLASS] MESSAGE Name IS GeerbterName`, `MESSAGE Name [IS GeerbterName] IN Basis` | Gibt einer geerbten Nachricht einen weiteren Namen oder legt bei Mehrfachvererbung die Basisklasse fest. Plypper liefert `CSYMULTI.CH` als Include für Quellen mit `IN`. |
| `MESSAGE Name IS NULL`, `MESSAGE Name IS DEFERRED` | Eine Nullmethode liefert `NIL`. Eine aufgeschobene Methode ohne Überschreibung meldet `CLASS(Y)/60`. |
| `[CLASS] VAR Alias IS GeerbtesFeld` | Legt einen Lese- und Schreibalias für das geerbte Feld an. |
| `MESSAGE Name [IS Zielname] TO Feld`, `VAR Alias IS Zielfeld TO Feld` | Leitet Aufrufe bzw. Feldzugriffe an das Objekt im Zielfeld weiter. `TO SENDER` und `Sender()` adressieren den Delegator. |
| `@:Methode(…)` | Ruft die Methodenimplementierung der aktuell definierenden Klasse direkt auf. |
| `METHOD Name CONSTRUCTOR`, `METHOD Name CTOR` | Stellt `Klasse():Name(…)` als weiteren Konstruktor bereit. Der Rückgabewert stammt aus der Instanzmethode. |

`CLASS VAR … IS` erstellt einen Alias auf Klassenebene. `CLASS VAR … TO` und `CLASS MESSAGE … TO` leiten Feldzugriffe oder Nachrichten an das Objekt in der bezeichneten Klassenvariablen weiter. [Klassenaliasse](../../referenz/dos/fall121/README.de.md)

Bei `VAR Feld IN Basis` beginnt der qualifizierte Eintrag im gemessenen Profil mit einem eigenen `NIL`-Wert. Ein Zugriff auf den mit `VAR Alias IS Feld IN Basis` deklarierten Alias meldet im archivierten DOS-Profil `CLASS(Y)/20`. Plypper bildet diese Ergebnisse für neu kompilierten Bytecode ab. [Qualifizierte Felder](../../referenz/dos/fall122/README.de.md) · [Mehrfachvererbung bei Nachrichten](../../referenz/dos/fall119/README.de.md)

## Objektinspektion im Debugger

Im Bereich **Variablen** zeigt ein aufgeklapptes Class(y)-Objekt seine Felder und die Ergebnisse von Methoden mit `ACCESS`. `VAR … INTERNAL` blendet das Feld dort aus. Ein eigenes `AsString()` liefert die Kurzbeschreibung. `MESSAGE AsString METHOD CsyNameStr` verbindet Klassenname und den Wert von `:Name`. Markiere für `ACCESS` Methoden, die ohne Argumente ausgewertet werden können und den Programmzustand beim Lesen unverändert lassen. [Objektbeschreibungen](../../referenz/dos/fall124/README.de.md)

## Skalare Werte, Symbole und Systemklassen

Arrays, Blöcke, Zeichenfolgen, Datum, Zahlen, logische Werte und `NIL` beantworten `:Class`, `:ClassName` und `:ClassH`. Zeichenfolgen und Arrays liefern ihre Länge über `:Size()`. Blöcke können mit `:Eval()` ausgeführt werden. `Symbol():New(cName)` und `Symbol():Name` erzeugen ein Symbolobjekt. `oSymbol:Exec(…)` ruft die gleichnamige Funktion auf und `oSymbol:IsEqual(oAnderes)` vergleicht die Namen. [DOS-Vergleich](../../referenz/dos/fall116/README.de.md)

`Error()`, `TBColumn()`, `TBrowse()` und `Get()` liefern Klassenobjekte für `:New(…)` oder als Basisklassen. Für `Get` sind Fokus, Puffer, Einfügen, Übernehmen und `ReadModal()` mit einer Unterklasse geprüft. Der Browse-Test verwendet Unterklassen, Kopfzeile, Breite, Fußzeile, `SkipBlock`, `GoTopBlock`, `GoBottomBlock` und `ForceStable()`. Der `SkipBlock` gibt die tatsächlich zurückgelegte vorzeichenbehaftete Zeilenzahl zurück. [Konstruktion](../../referenz/dos/fall117/README.de.md) · [Interaktive Systemklassen](../../referenz/dos/fall123/README.de.md)
