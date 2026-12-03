# CA-Clipper 5.3 – Befehlsreferenz

[English](clipper-befehle.md)

Die Tabellen zeigen gebräuchliche Formen, die Plypper verarbeitet. Zusätzliche Klauseln und treiberspezifische Grenzen stehen bei den jeweiligen Profilen oder in den verlinkten Referenzfällen. Die [Standardregeln](../../plypper/include/STD.CH) zeigen auch Schreibweisen, die der Präprozessor umformt. [Funktionsreferenz](clipper-funktionen.de.md) · [Kompatibilitätsprofile](../clipper-syntax.de.md)

## Programmstruktur, Ablauf und Variablen

| Befehl und Syntax | Wirkung |
| --- | --- |
| `ACCEPT [cPrompt] TO Variable` | Liest eine Zeile als Zeichenkette. |
| `ANNOUNCE Symbol` | Gibt dem Linker einen Modulnamen bekannt. |
| `BEGIN SEQUENCE … [RECOVER [USING Fehler] …] END SEQUENCE` | Fängt einen `BREAK` aus dem Block oder einer aufgerufenen Routine ab. `USING` bindet dessen Argument. |
| `CALL Routine [WITH Argumente]` | Ruft ein gebundenes Ziel auf. Ein historisches DOS-Assemblerziel benötigt eine Plypper-Implementierung. |
| `CANCEL`, `QUIT` | Beenden das Programm. Ein mit `ErrorLevel()` gesetzter Status steht dem Aufrufer zur Verfügung. |
| `CLEAR ALL` | Schließt Arbeitsbereiche und bereinigt den Laufzeitzustand einschließlich GET-Liste und dynamischer Variablen. |
| `CLEAR MEMORY` | Räumt dynamische Speichervariablen auf. |
| `DECLARE Array[Groesse]` | Deklariert ein dynamisches Array. |
| `DO Prozedur [WITH Argumente]` | Ruft eine Prozedur auf. Ein `@Name` bindet ein Argument an die Variable des Aufrufers. |
| `DO CASE … CASE Bedingung … [OTHERWISE …] ENDCASE` | Führt den ersten passenden Fall aus. |
| `DO WHILE Bedingung … ENDDO` | Prüft die Bedingung vor jedem Durchlauf. `LOOP` setzt die Schleife fort, `EXIT` verlässt sie. |
| `EXIT PROCEDURE Name()` | Meldet eine Prozedur für das reguläre Programmende an. |
| `EXTERNAL Symbol, …`, `REQUEST Symbol, …` | Deklarieren benötigte Linkersymbole. `REQUEST DBFCDX` benennt den CDX-Treiber. |
| `FIELD Name, … [IN Alias]` | Kennzeichnet Datenbankfelder für die Namensauflösung. |
| `FOR zaehler := Start TO Ende [STEP Schritt] … NEXT` | Wiederholt den Block für die angegebene Zahlenfolge. Der Standardschritt ist 1. |
| `FUNCTION Name([Parameter, …])` | Beginnt eine Funktion. `RETURN Ausdruck` gibt ihr Ergebnis zurück. |
| `IF Bedingung … [ELSEIF Bedingung …] [ELSE …] ENDIF` | Wählt den ersten zutreffenden Zweig. |
| `INIT PROCEDURE Name()` | Meldet eine Prozedur für die Ausführung vor dem normalen Einstieg an. |
| `INPUT [cPrompt] TO Variable` | Liest eine Eingabe und wertet sie als Clipper-Ausdruck aus. |
| `LOCAL Name [:= Ausdruck], …` | Legt Variablen des aktuellen Routinenaufrufs an. |
| `MEMVAR Name, …` | Kennzeichnet Symbole als dynamische Speichervariablen. |
| `NOTE Kommentar` | Leitet einen Kommentar bis zum Zeilenende ein. |
| `PARAMETERS Name, …` | Bindet die Argumente der Routine an dynamische Parametervariablen. |
| `PRIVATE Name [:= Ausdruck], …` | Macht dynamische Variablen im Aufruf und in den von ihm aufgerufenen Routinen verfügbar. |
| `PROCEDURE Name([Parameter, …])` | Beginnt eine Prozedur. |
| `PUBLIC Name [:= Ausdruck], …` | Legt eine programmweit sichtbare dynamische Variable an. |
| `RELEASE Name, …` | Entfernt die benannten dynamischen Variablen. |
| `RESTORE FROM Datei [ADDITIVE]` | Lädt Speichervariablen aus einer MEM-Datei. `ADDITIVE` erhält die vorhandenen Variablen bis auf überschriebene Namen. |
| `RETURN [Ausdruck]` | Verlässt die Routine. Ohne Ausdruck ist der Rückgabewert `NIL`. |
| `RUN Kommando` | Übergibt ein Kommando an die Shell des Hostsystems. |
| `SAVE TO Datei ALL [LIKE Muster / EXCEPT Muster]` | Schreibt dynamische Variablen in eine MEM-Datei und kann die Namen filtern. |
| `SET PROCEDURE TO Datei [ADDITIVE]` | Benennt ein Prozedurmodul. Beim Plypper-Build müssen benötigte Routinen in den Buildquellen vorhanden sein. |
| `STATIC Name [:= Ausdruck], …` | Hält eine Variable über Aufrufe hinweg. Auf Modulebene bleibt sie im Quellmodul sichtbar. Vor `FUNCTION` oder `PROCEDURE` beschränkt `STATIC` den Zugriff auf das Modul. |
| `STORE Ausdruck TO Name, …` | Weist denselben Wert einem oder mehreren Zielen zu. |
| `WAIT [cPrompt] [TO Variable]` | Zeigt einen Hinweis und wartet auf eine Taste. Die optionale Variable erhält die Eingabe. |

[Kontrollfluss](../../referenz/dos/fall05) · [Speichervariablen](../../referenz/dos/fall17) · [Fehlerbehandlung](../../referenz/dos/fall36) · [MEM-Dateien](../../referenz/dos/fall105)

## Datenbank und Arbeitsbereiche

| Befehl und Syntax | Wirkung |
| --- | --- |
| `APPEND BLANK` | Fügt in der aktuellen Tabelle einen leeren Datensatz hinzu. |
| `APPEND FROM Datei [FIELDS Liste] [FOR Bedingung]` | Übernimmt Zeilen aus DBF, SDF oder einem unterstützten DELIMITED-Format. |
| `AVERAGE Ausdruck, … [TO Variable, …]` | Berechnet Mittelwerte für die ausgewählten Datensätze. |
| `CLOSE [Alias]`, `CLOSE DATABASES`, `CLOSE INDEXES`, `CLOSE ALL` | Schließt den angegebenen oder aktuellen Arbeitsbereich, alle Datenbanken, die geöffneten Indizes oder Datenbanken und Format. |
| `COMMIT` | Schreibt ausstehende Änderungen der geöffneten Arbeitsbereiche. |
| `CONTINUE` | Setzt eine mit `LOCATE` begonnene Suche fort. |
| `COPY STRUCTURE TO Datei [FIELDS Liste]` | Erzeugt eine leere DBF mit dem Schema der aktuellen Tabelle bzw. der ausgewählten Felder. |
| `COPY STRUCTURE EXTENDED TO Datei` | Schreibt die Felddefinitionen als Datensätze einer Strukturtabelle. |
| `COPY TO Datei [FIELDS Liste] [FOR Bedingung]` | Exportiert Datensätze. `SDF` bzw. `DELIMITED` kann Text als Zielformat auswählen. |
| `COUNT [TO Variable] [FOR Bedingung]` | Zählt die ausgewählten Datensätze. |
| `CREATE Datei [FROM Struktur] [VIA Treiber] [ALIAS Alias] [NEW]` | Erzeugt und öffnet eine DBF. `FROM` verwendet eine vorhandene Strukturtabelle, ohne `FROM` entsteht eine leere Tabelle zur Aufnahme von Felddefinitionen. Für den direkten Aufbau aus einem Array eignet sich `DBCREATE()`. |
| `DELETE [Bereich] [FOR Bedingung]` | Markiert Datensätze als gelöscht. Ohne Auswahl wirkt der Befehl auf den aktuellen Datensatz. |
| `DISPLAY [Ausdruck, …] [Bereich]`, `LIST [Ausdruck, …] [Bereich]` | Zeigen Datensätze oder die Ergebnisse angegebener Ausdrücke an. |
| `GO TOP`, `GO BOTTOM`, `GO nSatz`, `GOTO nSatz` | Positionieren innerhalb des Arbeitsbereichs. `GO nSatz` verwendet eine physische Datensatznummer. |
| `JOIN WITH Alias TO Datei FOR Bedingung [FIELDS Liste]` | Schreibt passende Kombinationen aus den beiden Arbeitsbereichen in eine neue DBF. |
| `LOCATE [FOR Bedingung] [WHILE Bedingung]` | Sucht den ersten passenden Datensatz im angegebenen Bereich. `FOUND()` meldet das Ergebnis. |
| `PACK` | Entfernt als gelöscht markierte Datensätze physisch. Der Arbeitsbereich muss exklusiv geöffnet sein. |
| `RECALL [Bereich] [FOR Bedingung]` | Nimmt Löschmarkierungen zurück. |
| `REPLACE Feld WITH Ausdruck [, Feld WITH Ausdruck] [Bereich]` | Ändert Felder im aktuellen Arbeitsbereich. `ALL` und `FOR` erlauben Sammeländerungen. |
| `SELECT Alias`, `SELECT nBereich` | Wechselt den Arbeitsbereich. `SELECT 0` wählt einen freien Arbeitsbereich. |
| `SET DELETED ON/OFF` | Steuert, ob die Navigation gelöschte Datensätze ausblendet. |
| `SET EXCLUSIVE ON/OFF` | Setzt die Voreinstellung für spätere Tabellenöffnungen. |
| `SET FILTER TO [Bedingung]` | Schränkt sichtbare Datensätze im aktuellen Arbeitsbereich ein. Ohne Ausdruck wird der Filter entfernt. |
| `SET MEMOBLOCK TO nGroesse` | Setzt die Vorgabe für die Blockgröße unterstützter Memoformate. |
| `SET OPTIMIZE ON/OFF` | Speichert die Einstellung für das Programm. Die historische Optimierungsstrategie ist offen. |
| `SET RELATION TO Ausdruck INTO Alias [ADDITIVE]` | Hält den Zielarbeitsbereich beim Navigieren anhand eines Schlüssels in Beziehung. `SET RELATION TO` löst die Verknüpfungen. |
| `SKIP [nAnzahl] [ALIAS Alias]` | Bewegt den Datensatzzeiger um die angegebene Anzahl. Standard ist 1. |
| `SORT TO Datei ON Feld, … [FOR Bedingung]` | Schreibt eine physisch sortierte Kopie in eine neue DBF. |
| `SUM Ausdruck, … [TO Variable, …]` | Summiert die Ausdrücke über die ausgewählten Datensätze. |
| `TOTAL ON Ausdruck TO Datei [FIELDS Liste]` | Verdichtet aufeinanderfolgende Sätze mit gleichem Schlüssel nach dem geprüften Gruppenprofil. |
| `UNLOCK`, `UNLOCK ALL` | Geben Sperren des aktuellen Arbeitsbereichs bzw. aller Arbeitsbereiche frei. |
| `UPDATE FROM Alias ON Ausdruck REPLACE Feld WITH Wert` | Überträgt Werte nach Schlüsseln in die aktuelle Tabelle. |
| `USE [Datei] [ALIAS Name] [NEW] [SHARED/EXCLUSIVE] [READONLY] [VIA Treiber] [INDEX Liste]` | Öffnet eine DBF mit den angegebenen Einstellungen. Ohne Datei schließt der Befehl den aktuellen Arbeitsbereich. |
| `ZAP` | Entfernt alle Datensätze aus einer exklusiv geöffneten Tabelle. |

Häufige Auswahlklauseln sind `ALL`, `REST`, `NEXT n`, `RECORD n`, `FOR` und `WHILE`. Welche Klauseln zusammen verarbeitet werden, hängt vom jeweiligen Befehl ab. [DBF-How-to](../howtos/clipper-dbf.de.md) · [Transferklauseln und Formate](../formate.de.md#dbf-importieren-und-exportieren) · [SORT und Strukturdateien](../../referenz/dos/fall100) · [JOIN, TOTAL und UPDATE](../../referenz/dos/fall104)

## Indizes und Suchreihenfolge

| Befehl und Syntax | Wirkung |
| --- | --- |
| `DELETE TAG Name [IN Datei]` | Entfernt den angegebenen CDX-Tag. |
| `FIND Suchwert` | Sucht einen Zeichenwert im aktiven Index. Für Ausdruckswerte eignet sich `SEEK`. |
| `INDEX ON Ausdruck TO Datei`, `INDEX ON Ausdruck TAG Name [TO Datei]` | Erstellt einen NTX-Index oder einen CDX-Tag. Geprüfte Zusätze umfassen `FOR`, `DESCENDING`, `UNIQUE` und `EVAL … EVERY …`. Weitere Varianten der Datensatzauswahl sind offen. |
| `REINDEX` | Baut die geöffneten Indizes neu auf. |
| `SEEK Ausdruck` | Sucht den Schlüssel im aktiven Index. `FOUND()` unterscheidet den Treffer von einer Position durch `SOFTSEEK`. |
| `SET DESCENDING ON/OFF` | Kehrt die logische Reihenfolge des aktiven Index um bzw. stellt sie wieder her. |
| `SET INDEX TO [Datei, …] [ADDITIVE]` | Öffnet Indexdateien. `ADDITIVE` erhält bereits geöffnete Indizes. Ohne Liste werden die Indizes geschlossen. |
| `SET ORDER TO [nIndex]`, `SET ORDER TO TAG Name [IN Datei]` | Wählt den aktiven Index bzw. Tag. `SET ORDER TO 0` wählt die physische Datensatzreihenfolge. |
| `SET SCOPE TO [Untergrenze [, Obergrenze]]` | Setzt oder löscht die Schlüsselgrenzen für den aktiven Index. |
| `SET SCOPEBOTTOM TO [Ausdruck]`, `SET SCOPETOP TO [Ausdruck]` | Setzen bzw. löschen je eine Schlüsselgrenze. |
| `SET SOFTSEEK ON/OFF` | Erlaubt bei einer erfolglosen Suche das Positionieren beim nächsten passenden Schlüssel in Suchreihenfolge. |
| `SET UNIQUE ON/OFF` | Setzt die Voreinstellung für die Behandlung doppelter Schlüssel bei neu aufgebauten Indizes. |

[NTX und CDX](../formate.de.md#dbf-indizes-und-memos) · [Scopes und Tags](../../referenz/dos/fall103) · [Indexaufbau](../../referenz/dos/fall113)

## Bildschirm, Tastatur und Formulare

| Befehl und Syntax | Wirkung |
| --- | --- |
| `? [Ausdruck, …]`, `?? [Ausdruck, …]` | Schreiben Ausdrücke mit bzw. ohne vorherigen Zeilenwechsel. |
| `@ Zeile, Spalte`, `@ Zeile, Spalte SAY Ausdruck [PICTURE Maske] [COLOR Farbe]` | Positionieren den Cursor oder schreiben formatierten Text. Zeile und Spalte beginnen bei 0. |
| `@ Oben, Links, Unten, Rechts BOX Rahmen [COLOR Farbe]` | Zeichnet einen Rahmen mit optionaler Füllung aus der Rahmenzeichenfolge. |
| `@ Oben, Links CLEAR TO Unten, Rechts` | Löscht die Zellen des Ausschnitts in der aktuellen Textfarbe und positioniert den Cursor. |
| `@ Zeile, Spalte GET Variable [PICTURE Maske] [WHEN Ausdruck] [VALID Ausdruck]` | Registriert ein Eingabefeld für das nächste `READ`. `WHEN` entscheidet über das Betreten, `VALID` über das Verlassen. Mit `RANGE Untergrenze,Obergrenze` muss ein geänderter Feldwert zwischen den beiden Grenzen einschließlich liegen. |
| `@ … GET Variable CHECKBOX …` | Bindet einen logischen Wert an eine bedienbare Checkbox. |
| `@ … GET Variable LISTBOX aEintraege` | Bindet eine Position oder einen Zeichenwert an eine sichtbare Liste. |
| `@ … GET Variable PUSHBUTTON …` | Registriert eine Schaltfläche für die Textmaske. Der geprüfte Umfang enthält Tastatur und `STATE`. |
| `@ … GET Variable RADIOGROUP …` | Registriert eine per Tastatur bedienbare Gruppe. |
| `@ … GET Variable TBROWSE …` | Bindet einen Browse an die Eingabemaske. Der DOS-Vergleich deckt Tastaturnavigation ab. |
| `@ Zeile, Spalte PROMPT Text [MESSAGE Hinweis]`, `MENU TO Variable` | Sammeln Menüzeilen und starten die Auswahl. Die Variable erhält die einsbasierte Position oder 0 bei Abbruch. |
| `@ Oben, Links TO Unten, Rechts [DOUBLE] [COLOR Farbe]` | Zeichnet einen einfachen oder doppelten Textlinienrahmen. |
| `CLEAR GETS`, `CLEAR SCREEN`, `CLS`, `CLEAR TYPEAHEAD` | Leeren GET-Liste, Textbildschirm oder Tastaturpuffer. `CLEAR` kombiniert Bildschirm und GET-Liste. |
| `KEYBOARD cTasten` | Stellt Tasten für darauffolgende Eingabe bereit. |
| `READ [SAVE]` | Verarbeitet die registrierten GETs. `SAVE` erhält die Liste für spätere Eingabe. |
| `SAVE SCREEN [TO Variable]`, `RESTORE SCREEN [FROM Variable]` | Sichern oder laden die Textzellen und Attribute über die interne Sicherung oder eine Variable. |
| `SET BELL ON/OFF`, `SET INTENSITY ON/OFF`, `SET SCOREBOARD ON/OFF` | Setzen Formular- oder Bildschirmoptionen. Der Host bildet die Darstellung über das Textprofil ab. |
| `SET COLOR TO [Farbe, …]`, `SET CURSOR ON/OFF` | Setzen die Textfarben oder zeigen bzw. verbergen den Cursor. |
| `SET CONFIRM ON/OFF`, `SET ESCAPE ON/OFF` | Steuern die Feldbestätigung und den Abbruch von `READ` mit Esc. |
| `SET DELIMITERS ON/OFF`, `SET DELIMITERS TO cZeichen` | Verwalten die Begrenzungszeichen der GET-Anzeige. |
| `SET EVENTMASK TO nMaske` | Setzt die Ereignismaske. Die unterstützten Eingabeereignisse hängen vom Hostprofil ab. |
| `SET FORMAT TO [Datei]` | Verknüpft bzw. löst das Formatprogramm für Bildschirmformulare. |
| `SET FUNCTION nTaste TO cText` | Legt eine Texteingabe für eine Funktionstaste fest. |
| `SET KEY nTaste TO [Prozedur]` | Bindet eine Prozedur an einen Tastencode oder entfernt die Belegung. |
| `SET MESSAGE TO [nZeile [CENTER]]` | Legt die Hinweiszeile eines Menüs und ihre optionale Zentrierung fest. |
| `SET TYPEAHEAD TO [nGroesse]` | Setzt die Größe des Tastaturpuffers. Ohne Wert gilt 50. |
| `SET VIDEOMODE TO 3/18` | Schaltet im IDE-Textpanel zwischen Text und VGA-Grafikfläche um. |
| `SET WRAP ON/OFF` | Erlaubt den Umlauf am Ende der Menüauswahl. |

[Textbildschirm](../textbildschirm.de.md) · [Masken und Eingabe](../../referenz/dos/fall03/README.de.md) · [Erweiterte GET-Steuerelemente](../../referenz/dos/fall93/README.de.md)

## Dateien, Pfade, Druck und Berichte

| Befehl und Syntax | Wirkung |
| --- | --- |
| `COPY FILE Quelle TO Ziel` | Kopiert eine Datei. |
| `DELETE FILE Datei`, `ERASE Datei` | Löschen eine Datei. Dieser Befehl betrifft die Datei auf dem Datenträger. |
| `DIR [Maske]` | Listet passende Dateien. |
| `EJECT` | Schreibt einen Seitenvorschub an die Druckausgabe. |
| `LABEL FORM Datei [TO PRINTER] [TO FILE Ziel]` | Schreibt Etiketten anhand einer gespeicherten Vorlage im geprüften Layoutprofil. |
| `RENAME Alt TO Neu` | Benennt eine Datei um. |
| `REPORT FORM Datei [TO PRINTER] [TO FILE Ziel]` | Gibt einen Bericht anhand einer gespeicherten Vorlage aus. Weitere Gruppen-, Seiten- und Layoutvarianten sind offen. |
| `SET ALTERNATE ON/OFF`, `SET ALTERNATE TO [Datei [ADDITIVE]]` | Schaltet die zusätzliche Textdateiausgabe und legt ihr Ziel fest. |
| `SET CONSOLE ON/OFF` | Schaltet die reguläre sichtbare Konsolenausgabe. |
| `SET DEFAULT TO [Pfad]`, `SET PATH TO [Suchpfade]` | Setzen das Standardverzeichnis bzw. die Suchpfade für die unterstützten Dateizugriffe. |
| `SET DEVICE TO SCREEN/PRINTER` | Wählt das Ziel für positionierte Ausgabe. |
| `SET MARGIN TO [nSpalten]` | Setzt den Rand der Druckausgabe. |
| `SET PRINTER ON/OFF`, `SET PRINTER TO [Datei [ADDITIVE]]` | Schaltet Druckumleitung und setzt die Zieldatei. |
| `TEXT … ENDTEXT` | Gibt einen mehrzeiligen Textblock aus. |
| `TYPE Datei [TO PRINTER] [TO FILE Ziel]` | Gibt eine Textdatei aus und kann sie umleiten. |

[Druck- und Textdateien](../formate.de.md#druck--und-textdateien) · [Pfade](../../referenz/dos/fall50/README.de.md) · [Berichte und Etiketten](../../referenz/dos/fall112)

## Datum, Zahlen und Ausdrücke

| Syntax | Wirkung |
| --- | --- |
| `SET CENTURY ON/OFF` | Steuert die Jahresbreite der Datumsanzeige. |
| `SET DATE [TO] Stil`, `SET DATE FORMAT [TO] Maske` | Setzen das Format von `CTOD()` und `DTOC()`. |
| `SET DECIMALS TO nStellen`, `SET FIXED ON/OFF` | Steuern die Dezimaldarstellung der Ausgabe. Der numerische Wert bleibt erhalten. |
| `SET EPOCH TO nJahr` | Setzt den Beginn des Fensters für zweistellige Jahresangaben. |
| `SET EXACT ON/OFF` | Steuert den Zeichengleichheitsoperator `=`. `==` verlangt exakte Gleichheit. |
| `:=`, `+=`, `++` | Weisen Werte zu oder ändern eine zuweisbare Variable, ein Feld oder ein Arrayelement. |
| `Alias->Feld`, `Alias->(Ausdruck)` | Liest ein Feld oder wertet einen Ausdruck im angegebenen Arbeitsbereich aus. |
| `&Variable`, `&(Ausdruck)` | Wertet einen Makrotext zur Laufzeit aus. |
| `#include`, `#define`, `#undef` | Laden Header und verwalten Präprozessormakros. |
| `#ifdef`, `#ifndef`, `#else`, `#endif` | Steuern bedingte Kompilierung anhand vorhandener Makros. |
| `#command`, `#xcommand`, `#translate`, `#xtranslate` | Legen Umformungsregeln mit Ausdrucks-, Listen- und optionalen Markern fest. `#error` und `#stdout` sind offen. |

[Datum](../../referenz/dos/fall10) · [Zahlenformate](../../referenz/dos/fall31) · [Codeblöcke](../../referenz/dos/fall46/README.de.md)
