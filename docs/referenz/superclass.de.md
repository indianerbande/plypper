# SuperClass

[English](superclass.md)

Plypper implementiert die Laufzeitfunktionen, in die ein SuperClass-Header die Klassendeklaration übersetzt. Ein bestehendes Projekt lädt sein lokal vorhandenes `SUPERCLS.CH` über `-I <Verzeichnis>` oder über `build.includeDirectories` in der Projektdatei. Neue Beispiele können die Laufzeitfunktionen direkt verwenden. [Konto-Beispiel](../howtos/superclass-konto.de.md) · [Projektdatei](../formate.de.md#projektdatei)

## Befehle mit SUPERCLS.CH

Wähle für ein Modul mit `SUPERCLS.CH` das SuperClass-Profil. Ein zusätzliches aktives Include von `CLASS(Y).CH` führt zu Compilerfehler `R2001`. [Klassenprofile](../clipper-syntax.de.md#unterstützte-profile)

Die Tabelle zeigt die Formen des geprüften Headerprofils. Die tatsächlich akzeptierten Schreibweisen richten sich nach den Regeln im Header der jeweiligen Installation.

| Befehl oder Klausel | Wirkung |
| --- | --- |
| `CLASS Name … END CLASS` | Baut die Definition auf und stellt eine PRG-Funktion bereit, über die neue Instanzen entstehen. |
| `CLASS Name INHERIT FROM Basis`, `INHERIT FROM Basis` | Übernimmt Mitglieder einer Basisklasse. Im geprüften Mehrfachvererbungsprofil hat die später übernommene Definition bei Namenskonflikten Vorrang. |
| `VAR Feld` | Deklariert ein Instanzfeld. Die Anfangsbelegung ist `NIL`. |
| `PROTECTED`, `EXPORTED`, `READ ONLY` | Steuern die Sichtbarkeit folgender Instanzfelder. Sie entsprechen im Laufzeitprofil `P`, `E` und `R`. |
| `METHOD`, `MESSAGE Name METHOD Funktion` | Verknüpfen die Nachricht mit einer PRG-Methode. Der registrierte Block erhält das Objekt und die Nachrichtenargumente. |
| `MESSAGE Name BLOCK bBlock` | Registriert den Codeblock einer Nachricht direkt. |
| `PUBLIC METHODS`, `PROTECTED METHODS`, `PRIVATE METHODS` | Setzen die Sichtbarkeit folgender Methoden. Auf geschützte und private Methoden können Methoden derselben konkreten Klasse zugreifen. |
| `RENAME VAR`, `RENAME MESSAGE` | Benennen beibehaltene geerbte Felder bzw. Nachrichten um. |
| `DELETE VAR`, `DELETE MESSAGE` | Entfernen geerbte Felder bzw. Nachrichten aus der neuen Definition. |
| `::`, `:super(…)`, `:qsuper(…)` | Headerformen für Nachrichten an das aktuelle Objekt und für Basismethoden. Der direkte Laufzeitweg verwendet `SuperBlock()` und `Eval()`. |

## Laufzeitfunktionen

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `ChyClassDef(cName)` | Öffnet eine Definition und liefert `NIL`. Deklarationen danach betreffen die gerade offene Klasse. Alias `ChyClassDe()`. |
| `NewClassDef(cName)` | Schließt die offene Definition ab und liefert die numerische Klassenkennung für `NewObject()`. Alias `NewClassDe()`. |
| `NewObject(hKlasse)` | Gibt ein Objekt mit eigenen Feldbelegungen zurück. Initialwerte sind `NIL`. Ein Initialisierer lässt sich anschließend als normale Nachricht aufrufen. |
| `oObjekt:ClassH()`, `oObjekt:ClassName()` | Liefern die numerische Klassenkennung und den Klassennamen in Großbuchstaben. |
| `ChyVarType(cSichtbarkeit)` | Setzt den Modus für nachfolgende Felddeklarationen. `E` ist öffentlich, `P` geschützt, `R` extern lesbar. Der Aufruf liefert `NIL`. |
| `ChyInstName(cFeld)` | Registriert ein Feld im aktuellen Modus und liefert `NIL`. Alias `ChyInstNam()`. |
| `ChyMessType(cSichtbarkeit)` | Setzt den Modus für folgende Methoden. `E` ist öffentlich und der Standard. `P` und `R` sind die Modi für geschützte und private Methoden. Alias `ChyMessTyp()`. |
| `ChyMethod(cNachricht, bBlock)` | Registriert den Block und liefert `NIL`. Blocksignatur etwa `{\|self, arg\| Funktion(self, arg)}`. Aufrufer können Argumente per Referenz weitergeben. |
| `ChyInherit(oBasis)` | Kopiert Felder und Nachrichten aus der Definition des Basisobjekts. Übernommene Mitglieder lassen sich danach ändern oder überschreiben. Liefert `NIL`. |
| `SuperBlock(cBasis, cNachricht [, @bZiel])` | Liefert den Block einer bereits definierten Klasse und setzt gegebenenfalls die Übergabevariable. `Eval(bBlock, oInstanz, …)` führt ihn auf dem angegebenen Objekt aus. Fehlt die Klasse oder die Nachricht, bleibt die Übergabevariable unverändert. Der Aufruf liefert dann den dritten Parameter oder `NIL`. |
| `OClone(oInstanz)` | Gibt eine flache Kopie zurück. Neue Feldzuweisungen sind unabhängig. Enthaltene Arrays behalten ihre Referenzen. |
| `ChyRenameInst(cAlt, cNeu)`, `ChyRenameMeth(cAlt, cNeu)` | Benennen ein vorhandenes Feld bzw. eine Methode um und liefern `NIL`. Aliasse `ChyRenameI()` und `ChyRenameM()`. |
| `ChyDeleteInst(cFeld)`, `ChyDeleteMeth(cNachricht)` | Entfernen ein Feld bzw. eine Methode und liefern `NIL`. Aliasse `ChyDeleteI()` und `ChyDeleteM()`. |

Eine Methode kann auf geschützte und schreibgeschützte Felder einer anderen Instanz derselben konkreten Klasse zugreifen. Beim Lesen eines geschützten Feldes von außen oder aus einer anderen Klasse kommt `"protected"` zurück. Eine Zuweisung auf ein geschütztes oder extern schreibgeschütztes Feld liefert in diesen Fällen `"protected"` und erhält den bisherigen Wert. [DOS-Vergleich](../../referenz/dos/fall99/README.de.md)

Ein unzulässiger Aufruf einer geschützten oder privaten Methode ruft den Fehlerblock auf und beendet das Programm mit Status 1. Das gilt auch zwischen Instanzen einer Basis- und einer abgeleiteten Klasse. `SuperBlock()` kann den Block einer geschützten oder privaten Methode für einen ausdrücklichen Aufruf über `Eval()` abrufen. [DOS-Abbruchtest](../../referenz/dos/fall114/README.de.md)

`ChyDone` ist ein interner DOS-Einstieg von `NewClassDef()`. Ein direkter Aufruf `ChyDone()` meldet im verglichenen Profil `BASE/1133` bei `array assign`. [DOS-Vergleich](../../referenz/dos/fall99/README.de.md)
