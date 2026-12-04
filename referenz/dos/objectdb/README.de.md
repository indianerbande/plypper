# ObjectDB · Plypper-Profil und DOS-Referenz

[English](README.md)

`PLYPPER_LIBRARY_PROFILE=objectdb` aktiviert die ObjectDB-Klassen. `Db()`, `Table()` und `Column()` verwenden den Class(y)-Kern. Das Profil verarbeitet die archivierten `OBJECTDB.CH`- und `DDL.CH`-Header, NTX-Schlüsseldeklarationen und das Datenwörterbuch. Der DDL-Test linkt das vom Datenwörterbuch erzeugte `ObjectDB()` als eigenes Modul.

| Test | Abgedecktes Verhalten |
| --- | --- |
| [CHECK.PRG](CHECK.PRG) | `Db():Version()` liefert `1.2j`. |
| [DDLMAIN.PRG](DDLMAIN.PRG) und [SCHEMA.PRG](SCHEMA.PRG) | Schema aus den Original-Headern, Primärschlüssel, Fremdschlüssel mit erzeugtem Index, `SET TIMEOUT` und `SET IMPLICIT TRANSACTIONS`. |
| [TRANSACT.PRG](TRANSACT.PRG) | Lokaler Testbenutzer, Anmeldung mit richtigem und falschem Passwort, Verbindungsaufbau, Transaktionsstatus, Savepoints, Commit und Rollback. |
| [DATA.PRG](DATA.PRG) | Anlegen und Wiederöffnen einer befüllten DBF mit zwei Datensätzen. Der Vergleich prüft auch DBF-Felder und Datensatzbytes. |
| [INDEX.PRG](INDEX.PRG) | Primärschlüsselvorgaben, Groß-/Kleinschreibung, Eindeutigkeit und Indexnummern. |
| [RULE.PRG](RULE.PRG) | Ausdrückliche und voreingestellte Fremdschlüsselregeln sowie der Originalfehler bei abweichenden Spaltenbreiten. |
| [KEYFILES.PRG](KEYFILES.PRG) | Sechs Spaltenindizes im NTX-Format für Zeichen-, Zahlen-, Datums- und Logikfelder sowie gemischte Sortierrichtungen. Hinzu kommt der interne Index `.K01` für gelöschte Datensätze. Der Vergleich prüft Ausdrücke, Schlüsselbytes und Datensatznummern einschließlich Duplikaten. [READKEY.PRG](READKEY.PRG) prüft den Dateiaustausch in beide Richtungen. |
| [VLF.PRG](VLF.PRG) | VLF wird als Typ `V` mit Breite und Nachkommastellen null deklariert. Mit einem Primärschlüssel speichert DBFNTX die Spalte als `M(10)` in einer DBT. [VLFREAD.PRG](VLFREAD.PRG) prüft mehrblockigen und leeren Text in beide Richtungen. |
| [BINARY.PRG](BINARY.PRG) | `D2Bin()` und `Bin2D()` mit ODBMSC8 unter DOS. |
| [CTXDOS.PRG](CTXDOS.PRG) | `Context():New()` endet im Original mit beiden Archiven unter Clipper 5.3 und DBFNTX bei `DBFNTX/0/Operation not supported`. |
| [LOGDOS.PRG](LOGDOS.PRG) | Beide Originalarchive hinterlassen nach einem Abbruch ohne Datensatzänderung eine `.LOG` im DBF-Format und eine leere `.ODB` unter `LOG PATH`. |
| [LOGIMAGE.PRG](LOGIMAGE.PRG) | Die TXLOG-Routinen beider Originalarchive schreiben typisierte Vorher- und Nachher-Bilder. Plypper liest Zeichenketten, ganze und gebrochene Zahlen, Datums- und Logikwerte sowie NIL, auch bei Einträgen mit nur einem Bild. |
| [LOGCHECK.PRG](LOGCHECK.PRG), [LOGAPPLY.PRG](LOGAPPLY.PRG) und [LOGREAD.PRG](LOGREAD.PRG) | Beide Originalarchive erzeugen ein DOS-Log. Plypper prüft und revidiert Änderungen, eine Einfügung und eine Löschung. CA-Clipper liest die wiederhergestellte DBF, DBT und die Indizes. |
| [LOGLOGIN.PRG](LOGLOGIN.PRG) | Plypper meldet sich mit dem nach einem DOS-Abbruch hinterlassenen Benutzerkatalog beider Archive an und spielt das zugehörige Log automatisch ein. CA-Clipper liest anschließend die wiederhergestellten Datensätze, das Memo und die Indexreihenfolge. |

Plypper unterstützt natürlichen und indizierten Datensatzzugriff, Feldzugriffe, Einfügen, Ändern und Löschen. Indizes lassen sich über Alias, Nummer oder Deklaration auswählen. `Seek()` akzeptiert zusammengesetzte Schlüssel und Teilschlüssel. Ein [Plypper-Test](../../../tests/test_objectdb.py) prüft unabhängige Cursor, Eindeutigkeit, Aktivierung eines Index nach einem Savepoint, Änderungen eines bedingten Index beim Löschen und Rollback, Speicherung beim Commit und Änderungen an Tabellen außerhalb der Transaktion. Der DBFNTX-Fehler im Original blockiert den direkten DOS-Abgleich dieser Context-Operationen.

Plypper wendet `CASCADE`, `NULLIFY` und `RESTRICT` bei Änderungen und Löschungen eines referenzierten Datensatzes an. Die Plypper-Tests prüfen zusammengesetzte Fremdschlüssel, Kaskaden über mehrere Tabellen und das Zurücksetzen des gesamten Schreibvorgangs, wenn ein abhängiger Datensatz die Änderung ablehnt. Der Schlüsselwert 0 und ein fehlender Fremdschlüssel bleiben unterscheidbar. Kaskaden über Tabellen mit unterschiedlichem Transaktionsmodus laufen außerhalb einer offenen Transaktion.

Bei einem Commit über mehrere Tabellen legt Plypper ein Undo-Journal unter `LOG PATH` oder standardmäßig im Datenbankverzeichnis ab. Nach einem Prozessabbruch mitten im Commit stellt das nächste `Db():Open()` die DBFs und ihre Begleitdateien wieder her. Der Plypper-Test beendet den Prozess nach dem ersten DBF-Schreibvorgang, prüft die Wiederherstellung bytegenau und wiederholt den Commit. Das Journal verwendet das Plypper-Format.

Plypper-Sitzungen können gleichzeitig lesen, während eine Sitzung schreibt. Pro Datenbankverzeichnis schreibt jeweils eine Sitzung. Leser sehen bei offener Transaktion den zuletzt festgeschriebenen Stand von DBF, DBT und Indizes. Ein zweiter Schreiber wartet bis zu `nTimeout` Sekunden. Bei null meldet ObjectDB sofort Fehler 952. Ein Context mit einem inzwischen geänderten Datensatz meldet Fehler 901. Der Zwei-Prozess-Test deckt Commit, Rollback, einen wartenden Schreiber und einen Prozessabbruch bei geöffneten Tabellen ab. Diese Koordination gilt für Plypper-Sitzungen.

Das Profil hält die geprüften Spaltenindizes und den internen Löschindex mit der DBF konsistent. Vom Programm deklarierte temporäre, bedingte und Ausdrucksindizes verwenden den Plypper-Ausdrucksauswerter und bleiben im Speicher. Die originale `.LOG` enthält `TABLE`, `RECORD`, `PREIMAGE` und `POSTIMAGE`. Die Bildfelder verweisen auf typisierte Werte in der zugehörigen `.ODB`. Die Tests rufen die Originalroutinen von TXLOG direkt auf. Das reguläre Erzeugen eines Contexts scheitert in der verfügbaren DOS-Umgebung weiterhin.

Ein originales Log lässt sich mit dem folgenden Befehl als JSON prüfen. Beide Dateien bleiben dabei unverändert. Die Ausgabe unterscheidet ein fehlendes Bild, NIL innerhalb eines Bildes und ein leeres Datum.

```sh
python3 -m plypper objectdb-log LOG/OD000000.LOG
```

Mit `--dbf-dir` prüft Plypper die DBFs schreibgeschützt rückwärts gegen das Log. `--table ALIAS=DATEI` ordnet einen Tabellennamen aus dem Log bei Bedarf einer anderen DBF zu. Der Abgleich weist passende Bilder, unterbrochene Ketten sowie Konflikte und unvollständige Bilder aus.

Nach der Anmeldung und dem Öffnen der Datenbank kann die Anwendung in Plypper ausdrücklich `Db():RecoverLog("LOG/OD000000.LOG")` aufrufen. Dafür müssen die Tabellen deklariert, beschreibbar und transaktional sein. Beim Aufruf darf keine Transaktion geöffnet sein. Plypper prüft die vollständige Bildkette gegen die aktuellen Datensätze, lehnt unbekannte Indizes und unpassende Tabellendeklarationen ab und schreibt DBF, DBT und Indizes in einer Transaktion. Eingefügte Datensätze werden als gelöscht markiert, gelöschte Datensätze können am vorhandenen Platz wieder aktiviert werden. Die Methode gibt die Zahl der geänderten Datensätze zurück. Das originale Logpaar bleibt unverändert.

Nach der Passwortprüfung verwendet `Db():LogOn()` den Lognamen des unterbrochenen Benutzerkontos (Feld `F4` in `SYSUSERS.DBF`), wenn dessen Transaktionskennzeichen (`F5`) gesetzt ist. Die originale `.LOG` und `.ODB` gehören in den konfigurierten `LOG PATH` oder ohne diese Angabe ins Datenbankverzeichnis. Vor der Anmeldung muss die DOS-Sitzung beendet sein, und die zugehörigen Tabellen und Indizes müssen deklariert sein. Plypper nimmt die aufgezeichneten Änderungen zurück und löscht das Kennzeichen, bevor die Anmeldung Erfolg meldet. Danach kann die Anwendung wie gewohnt `Db():Open()` aufrufen. Bei einer fehlenden Begleitdatei oder einem Datensatzkonflikt meldet Plypper Fehler 913 und lässt das Kennzeichen für einen erneuten Versuch gesetzt.

Plypper lässt beide Originaldateien unverändert und speichert daneben den Verarbeitungsnachweis in `.plypper-objectdb-*.dos-logs`. Die wiederhergestellten Daten und ihr Nachweis werden gemeinsam festgeschrieben. Nach einem Abbruch während des Schreibens kann die Anmeldung den Vorgang wiederholen. Nach erfolgreichem Schreiben wird dasselbe unveränderte Log kein zweites Mal eingespielt. Logpaare inaktiver Konten bleiben unberührt. Für den DOS-Vergleich stammen Log und Benutzerkatalog aus den Originalarchiven. DOS liest die wiederhergestellten Dateien zurück. Die automatische Anmeldung läuft in Plypper.

Die installierte `OBJECTDB.LIB` exportiert 186 öffentliche Symbole. `ODBMSC8.LIB` exportiert 187, und beide Archive teilen 53 Namen. `OBJECTDB.LIB` enthält eigene Class(y)-Module. Beim DOS-Vergleich wird `ODBMSC8.LIB` mit der installierten `CLASSY.LIB` gelinkt. [OBJECTDB-Exporte](erwartet/OBJECTDB.TXT) · [ODBMSC8-Exporte](erwartet/ODBMSC8.TXT)

`python3 referenz/objectdb.py` führt Plypper gegen die gespeicherten DOS-Ergebnisse aus. Für `--dos` verweist `OBJECTDB_ROOT` auf die lokale Installation mit `LIB` und `INCLUDE`. Diese Option prüft auch die Archivexporte, die Original-Header und den Context-Fehler. `--inventory` prüft die Archivexporte zusätzlich zum Vergleich mit gespeicherten Ergebnissen.
