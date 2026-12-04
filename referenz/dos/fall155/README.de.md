# Fall 155 · RCOOP-Tabellen, Datensätze und NTX-Indizes

[English](README.md)

Dieser Fall verwendet das Laufzeitprofil `rcoop`. Das Prüfprogramm erzeugt mit `Structure` eine eigene DBF mit zwei Feldern. Es öffnet sie mit `Table`, ändert Datensätze über `Record` und `DBRecord` und erzeugt mit `Index:Create()` einen NTX-Index. Die Suche nach A und Z prüft sowohl die physische Satznummer als auch die gespeicherte Menge. [Prüfprogramm](CHECK.PRG) · [DOS-Ergebnisse](erwartet/RESULT.TXT)

| Bereich | Was der Vergleich prüft |
| --- | --- |
| Struktur und Öffnen | Feldtypen und -breiten, doppelte Felder, Löschen einer Spalte, Erzeugen mit einem Codeblock, Alias und Arbeitsbereich, erneutes Öffnen und Schließen. `Structure:Read()` liefert die Instanz zurück und lässt ihr Feldarray im gemessenen Aufruf leer. |
| Datensätze und Sperren | Feldnamen und Werte, Typprüfung, fehlendes Feld, Ändern und Zurückschreiben. In einer gemeinsam geöffneten DBF führt ein Schreibversuch ohne Satzsperre zu `DBFNTX/1022`. Bei gesetzter Satzsperre meldet die schreibgeschützte DBF `DBFNTX/1025`. |
| Indizes | Initialisierung und Existenzprüfung, Erzeugen und Anhängen einer NTX-Datei, `DBSEEK()`, Indexliste und Reihenfolge. Die Bibliothek sendet aus `IndexList:Open()` die Nachricht `Open` an `Index`. Die gelieferte Indexklasse antwortet mit `BASE/1004`. |
| Metadaten und Meldungen | Satzanzahl, Satzzeiger, Headergröße, Dateigröße, Memokennzeichen und Datumstyp. Ein programmeigener Dialogempfänger zeichnet die von `DBInfo:Show()` erzeugten deutschen und englischen Texte auf. |
| Weitere Klassen | Standardwerte und Referenzparameter der Öffnungsbedingungen, Schlüsselbedingungen, Übersetzungstabellen mit doppeltem Schlüssel sowie die älteren Klassen `DBField` und `DBRecord`. Die 13 Moduleinstiege mit Unterstrich liefern `NIL`. Die leere Klasse `View()` meldet beim Aufbau `BASE/1133`. |

**Schlüsselblock.** Die beiden Felder `ConditionBlock` und `ConditionText` haben getrennte Lesezugriffe. Beim Schreiben fallen die beiden Namen durch den vorangestellten Unterstrich auf dasselbe zehnstellige DOS-Symbol. `Index:SetCondition()` belegt daher das Textfeld und lässt den Block leer. Ein Erzeugungsversuch meldet dann `BASE/1004` bei `EVAL`. Der Vergleich setzt den Schlüsselblock über den fünften Objektslot, erzeugt danach die NTX mit `Index:Create()` und prüft die Suche über den geöffneten Index.

**Arbeitsbereiche und Wiederholungen.** `DBRecord:Read("READST")` liest aus dem beim Aufruf ausgewählten Arbeitsbereich und wählt erst danach den Bereich READST aus. `Table:Close()` kann bei gewechseltem Bereich die aktuell ausgewählte DBF schließen. `Table:Append()` und `:Lock()` greifen bei offener Tabelle auf die dynamische Variable `NTRIES` zu. Fehlt sie, meldet das Original `BASE/1003`. Ein negativer Wert überspringt den Versuch. Für erfolgreiches Anhängen prüft der Fall den Wert null. Die Sperrschleife der archivierten Implementierung verringert `NTRIES` selbst nicht.

Nach einem abgefangenen Fehler bei `View()` kann die DOS-SuperClass-Laufzeit eine weitere Klassenanlage durchführen und anschließend bei einer zuvor funktionsfähigen Methode `BASE/1004` für `EVAL` melden. Plypper meldet den ursprünglichen Fehler beim Anlegen von `View()` und behält die zuvor angelegten Klassen bei.

Eine separate DOS-Probe mit `Record:Lock(1,0)` ohne offenen Arbeitsbereich endete mit dem zuvor gesetzten Status 7, bevor die nächste Anweisung erreicht wurde.

Das gesonderte Leseprogramm öffnet DBF und NTX schreibgeschützt, läuft den Index in Schlüsselreihenfolge ab und sucht anschließend zwei Schlüssel. Plypper liest die gespeicherten DOS-Dateien. Beim frischen Lauf liest CA-Clipper zusätzlich das von Plypper angelegte Dateipaar. [Leseprogramm](READ.PRG) · [DOS-Leseergebnis](erwartet/lesen/RESULT.TXT)

Ein eigener Integrationstest hat die drei unveränderten Expo-SMS-Release-Module `XP_CRT.PRC`, `XP_ODB.PRC` und `XP_NET.PRC` unter CA-Clipper und Plypper ausgeführt. Der Testtreiber stellte drei Bildschirmmeldungsroutinen und synthetische Daten bereit. Die Anwendungsfunktionen `CreateDBF()` und `ReIndex()` erzeugten eine DBF mit 49 Feldern und vier Indizes. Eine RCOOP-`Table` öffnete die DBF. Die Anwendungsklasse `EXPORecord` legte über ihre eigenen Sperrroutinen einen Datensatz an, las ihn und änderte ihn. Anschließend las RCOOP-`DBRecord` den geänderten Kundennamen zurück. Alle vier Ausgabezeilen waren bytegleich, beide Läufe endeten mit Status 7.

`python3 referenz/programm.py fall155` prüft die gespeicherten Ergebnisse. Für einen frischen DOS-Lauf `RCOOP_ROOT` auf die Installation mit dem Unterverzeichnis `LIB` setzen und `python3 referenz/programm.py --dos fall155` ausführen. [Linkerdatei](programm.lnk)
