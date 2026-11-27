# Projektdatei, Bytecode und Datenbankdateien

## Projektdatei

`plypper.project.json` ist eine in UTF-8 kodierte JSON-Datei. `compile --project` und `run --project` laden dieselbe Datei. Alle Pfade darin sind absolut oder beziehen sich auf den Ordner der Projektdatei, auch wenn `build.workingDirectory` oder `run.workingDirectory` gesetzt sind. [Beispiel](../beispiele/einstieg/plypper.project.json)

| Feld | Typ | Bedeutung |
| --- | --- | --- |
| `version` | Ganzzahl | Pflichtfeld mit dem Wert `1`. |
| `sourceEncoding` | Zeichenkette | `cp437` für PRG- und CH-Quellen. Standard ist `cp437`. |
| `build.sources` | Liste von Pfaden | Pflichtfeld mit mindestens einer PRG-Datei. Die erste Quelle bestimmt den Programmeinstieg. |
| `build.output` | Pfad | Pflichtfeld mit dem Ausgabeziel. Übliche Endung ist `.ply`. `run --project` verwendet dieselbe Datei. |
| `build.includeDirectories` | Liste von Pfaden | Zusätzliche Include-Verzeichnisse in Suchreihenfolge. Standard ist die leere Liste. |
| `build.workingDirectory` | Pfad | Arbeitsverzeichnis des Compilers. Standard ist der Projektordner. |
| `build.warnings` | Boolesch | Aktiviert Compilerwarnungen. Standard ist `false`. |
| `run.workingDirectory` | Pfad | Arbeitsverzeichnis der Runtime. Standard ist der Projektordner. Relative Pfade für Anwendungsdaten beziehen sich beim Start auf dieses Verzeichnis. |
| `run.textMode` | Zeichenkette | Logisches Raster in Spalten × Zeilen. Standard ist `80x25`. Weitere Werte sind `80x43`, `80x50`, `132x25`, `132x43` und `132x50`. |

`build` ist ein Pflichtobjekt. `run` ist optional. [Projektloader](../plypper/project.py)

## Kompilierte Programme

Eine `.ply`-Datei enthält ein JSON-Objekt. Der Compiler schreibt es als ASCII und maskiert darin Zeichen außerhalb von ASCII mit JSON-Escapes.

| Feld | Bedeutung |
| --- | --- |
| `format` | Kennung `plypper-bytecode`. |
| `version` | Formatversion. Die Runtime liest derzeit Version 1, 2 und 3. Der Compiler wählt die Version nach den verwendeten Bytecode-Merkmalen. |
| `entry` | Symbol der Einstiegsroutine. |
| `initializers` | Geordnete Liste der Symbole, die beim Start initialisiert werden. |
| `routines` | Routinen nach Symbol. Jeder Eintrag enthält die Parameter und die Liste der Bytecode-Operationen. |

Zum Ausführen genügt die `.ply`-Datei zusammen mit der Runtime und gegebenenfalls den Anwendungsdaten. Um Programme zu ändern oder mit einer anderen Toolchain-Version neu zu bauen, die PRG- und CH-Quellen aufbewahren. [Linker und Formatkennung](../plypper/compiler.py) · [Bytecode-Ausgabe der CLI](../plypper/__main__.py)

## Compilerdiagnosen

`compile --diagnostics-format json` schreibt genau ein UTF-8-JSON-Array auf `stderr`. Ohne Diagnosen lautet der Inhalt `[]`. Jeder Eintrag enthält `file`, `line`, `column`, `severity`, `code` und `message`. Quellpfade sind absolut, die Zeile ist einsbasiert und die Spalte derzeit `null`. Fehler ohne Quellort verwenden `null` für `file`, `line` und `code`. Der Build endet mit Status 0 bei Erfolg, 2 bei Compilerfehlern und 1 bei Projekt-, Link- oder Dateifehlern. Standard bleibt die Clipper-kompatible Textausgabe in CP437.

## DBF, Indizes und Memos

Plypper verarbeitet OEM-DBF-Tabellen mit Zeichenfeldern (`C`), Zahlen (`N`), logischen Werten (`L`), Daten (`D`) und Textmemos (`M`). Zeichenfelder und Textmemos verwenden CP437. Zur DBF gehören je nach Treiber Begleitdateien für Memos und Indizes.

| Treiber | Memos | Indizes und geprüftes Profil |
| --- | --- | --- |
| `DBFNTX` | DBT in 512-Byte-Blöcken. | NTX in 1.024-Byte-Seiten. Geprüft sind unter anderem zusammengesetzte Schlüssel, doppelte Schlüssel, absteigende Reihenfolge und eindeutige Indizes. [NTX-Dateiaustausch](../referenz/dos/fall02) · [Absteigende Indizes](../referenz/dos/fall39) |
| `DBFCDX` | FPT-Textmemos. | CDX in 512-Byte-Seiten. Geprüft sind strukturelle und separate CDX-Dateien, mehrere Tags, verschiedene Schlüsseltypen sowie eindeutige, absteigende und bedingte Tags. [FPT und CDX-Dateiaustausch](../referenz/dos/fall66) · [Separate CDX-Dateien](../referenz/dos/fall68) · [Bedingte Tags](../referenz/dos/fall69) |

Beim Wechsel zwischen Clipper und Plypper die Tabelle schließen und DBF, Memo- und Indexdateien gemeinsam kopieren. Lokale Plypper-Prozesse koordinieren Schreibzugriffe mit `.<Dateiname>.plypper-locks`. Für die Wiederherstellung nach einem Prozessabbruch verwendet Plypper `.<Dateiname>.plypper-journal`. Gemeinsame Zugriffe verschiedener Laufzeiten oder über eine Netzfreigabe brauchen eine eigene Abnahme. [Sperrtest](../tests/test_shared_database.py) · [Wiederanlauftests](../tests/test_database_commit.py)

### DBF importieren und exportieren

```clipper
USE BESTAND
APPEND FROM ZUGANG FIELDS ARTNR, MENGE FOR MENGE > 0
COPY TO AUSZUG FIELDS ARTNR, MENGE FOR MENGE > 0
```

`APPEND FROM` liest die Quelldatei in physischer Reihenfolge und schreibt in die aktuelle Arbeitsfläche. Felder werden nach Namen zugeordnet. Gleichnamige Felder müssen denselben Datentyp haben. Bei abweichenden Feldbreiten verwendet Plypper das Layout der Zieltabelle. Ein Import aus derselben gemeinsam geöffneten Datei ist auf die beim Start vorhandenen Datensätze begrenzt.

`COPY TO` folgt dem aktiven Index und dem Filter der aktuellen Arbeitsfläche. Mit `FIELDS` bestimmt die Liste auch die Spaltenreihenfolge der neuen Tabelle. Der Export übernimmt Datensätze und Memos. Die Indexdateien der Quelle gehören nicht zum Export. Plypper weist ein geöffnetes Ziel oder ein Ziel mit bereits vorhandener gleichnamiger CDX-Datei ab.

Beide Befehle können über `FOR`, `WHILE`, `NEXT`, `RECORD`, `REST` oder `ALL` einen Ausschnitt wählen. Die Dateinamen dürfen als Literal oder als Ausdruck in Klammern angegeben werden. Ohne Endung wird `.DBF` verwendet. Ohne `VIA` verwendet der Befehl den Treiber der aktuellen Arbeitsfläche. Über `VIA "DBFNTX"` und `VIA "DBFCDX"` lassen sich DBT- und FPT-Textmemos beim Transfer umsetzen. [DBFNTX und Datensatzauswahl](../referenz/dos/fall97) · [DBFCDX, Memoaustausch und Fehlerobjekte](../referenz/dos/fall98)
