# SuperClass

[English](superclass.md)

Plypper implementiert die Laufzeitfunktionen, in die ein SuperClass-Header die Klassendeklaration übersetzt. Ein bestehendes Projekt lädt sein lokal vorhandenes `SUPERCLS.CH` über `-I <Verzeichnis>` oder über `build.includeDirectories` in der Projektdatei. Neue Beispiele können die Laufzeitfunktionen direkt verwenden. [Konto-Beispiel](../howtos/superclass-konto.de.md) · [Projektdatei](../formate.de.md#projektdatei)

## Befehle mit SUPERCLS.CH

Die Tabelle zeigt die Formen des geprüften Headerprofils. Die tatsächlich akzeptierten Schreibweisen richten sich nach den Regeln im Header der jeweiligen Installation.

| Befehl oder Klausel | Wirkung |
| --- | --- |
| `CLASS Name … END CLASS` | Baut die Definition auf und stellt eine PRG-Funktion bereit, über die neue Instanzen entstehen. |
| `CLASS Name INHERIT FROM Basis`, `INHERIT FROM Basis` | Übernimmt Mitglieder einer Basisklasse. Im geprüften Mehrfachvererbungsprofil hat die später übernommene Definition bei Namenskonflikten Vorrang. |
| `VAR Feld` | Deklariert ein Instanzfeld. Die Anfangsbelegung ist `NIL`. |
| `PROTECTED`, `EXPORTED`, `READ ONLY` | Steuern die Sichtbarkeit folgender Instanzfelder. Sie entsprechen im Laufzeitprofil `P`, `E` und `R`. |
| `METHOD`, `MESSAGE Name METHOD Funktion` | Verknüpfen die Nachricht mit einer PRG-Methode. Der registrierte Block erhält das Objekt und die Nachrichtenargumente. |
| `MESSAGE Name BLOCK bBlock` | Registriert den Codeblock einer Nachricht direkt. |
| `PUBLIC METHODS`, `PROTECTED METHODS`, `PRIVATE METHODS` | Markieren die folgenden Methoden. Der öffentliche Aufruf ist geprüft. Für externe Zugriffe auf geschützte und private Methoden stehen DOS-Vergleiche aus. |
| `RENAME VAR`, `RENAME MESSAGE` | Benennen beibehaltene geerbte Felder bzw. Nachrichten um. |
| `DELETE VAR`, `DELETE MESSAGE` | Entfernen geerbte Felder bzw. Nachrichten aus der neuen Definition. |
| `::`, `:super(…)`, `:qsuper(…)` | Headerformen für Nachrichten an das aktuelle Objekt und für Basismethoden. Der direkte Laufzeitweg verwendet `SuperBlock()` und `Eval()`. |

## Laufzeitfunktionen

| Aufruf | Ergebnis und Wirkung |
| --- | --- |
| `ChyClassDef(cName)` | Öffnet eine Definition und gibt sie zurück. Deklarationen danach betreffen die gerade offene Klasse. Die Schreibweise `ChyClassDe()` ist ebenfalls registriert. |
| `NewClassDef(cName)` | Schließt die offene Definition mit diesem Namen ab und gibt sie für `NewObject()` zurück. Alias `NewClassDe()`. |
| `NewObject(hKlasse)` | Gibt ein Objekt mit eigenen Feldbelegungen zurück. Initialwerte sind `NIL`. Ein Initialisierer lässt sich anschließend als normale Nachricht aufrufen. |
| `ChyVarType(cSichtbarkeit)` | Setzt den Modus für nachfolgende Felddeklarationen. `E` ist öffentlich, `P` geschützt, `R` extern lesbar. Der Aufruf liefert `NIL`. |
| `ChyInstName(cFeld)` | Registriert ein Feld im aktuellen Modus und liefert `NIL`. Alias `ChyInstNam()`. |
| `ChyMessType(cSichtbarkeit)` | Setzt den Modus für folgende Methoden. Standard ist `E` für öffentliche Methoden. Weitere Zugriffskombinationen stehen zur DOS-Abnahme an. Alias `ChyMessTyp()`. |
| `ChyMethod(cNachricht, bBlock)` | Registriert den Block und liefert `NIL`. Blocksignatur etwa `{\|self, arg\| Funktion(self, arg)}`. Aufrufer können Argumente per Referenz weitergeben. |
| `ChyInherit(oBasis)` | Kopiert Felder und Nachrichten aus der Definition des Basisobjekts. Übernommene Mitglieder lassen sich danach ändern oder überschreiben. Liefert `NIL`. |
| `SuperBlock(cBasis, cNachricht [, @bZiel])` | Liefert den Block einer bereits definierten Klasse und setzt gegebenenfalls die Übergabevariable. `Eval(bBlock, oInstanz, …)` führt ihn auf dem angegebenen Objekt aus. |
| `OClone(oInstanz)` | Gibt eine flache Kopie zurück. Neue Feldzuweisungen sind unabhängig. Enthaltene Arrays behalten ihre Referenzen. |
| `ChyRenameInst(cAlt, cNeu)`, `ChyRenameMeth(cAlt, cNeu)` | Benennen ein vorhandenes Feld bzw. eine Methode um und liefern `NIL`. Aliasse `ChyRenameI()` und `ChyRenameM()`. |
| `ChyDeleteInst(cFeld)`, `ChyDeleteMeth(cNachricht)` | Entfernen ein Feld bzw. eine Methode und liefern `NIL`. Aliasse `ChyDeleteI()` und `ChyDeleteM()`. |

Eine externe Leseoperation auf einem geschützten Feld liefert im geprüften Profil `"protected"`. Eine externe Zuweisung auf ein geschütztes oder schreibgeschütztes Feld liefert ebenfalls `"protected"` und erhält den bisherigen Wert. Methoden können die Felder ihres eigenen Objekts ändern. Meldet eine Anwendung ein fehlendes Mitglied, prüfe die geerbten Namen nach `RENAME` oder `DELETE`. [Vergleich mit DOS](../../referenz/dos/fall99/README.de.md) · [Laufzeitimplementierung](../../plypper/superclass.py)
