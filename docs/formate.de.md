# Projektdatei, Bytecode und Datenbankdateien

[English](formate.md)

## Projektdatei

`plypper.project.json` ist eine in UTF-8 kodierte JSON-Datei. `compile --project` und `run --project` laden dieselbe Datei. Alle Pfade darin sind absolut oder beziehen sich auf den Ordner der Projektdatei, auch wenn `build.workingDirectory` oder `run.workingDirectory` gesetzt sind. [Beispiel](../beispiele/einstieg/plypper.project.json)

| Feld | Typ | Bedeutung |
| --- | --- | --- |
| `version` | Ganzzahl | Pflichtfeld mit dem Wert `1`. |
| `sourceEncoding` | Zeichenkette | `cp437` für PRG-, PRC- und CH-Quellen. Standard ist `cp437`. |
| `build.sources` | Liste von Pfaden | Mindestens eine Clipper-Quelldatei, etwa `.PRG` oder `.PRC`. Die erste Quelle bestimmt den Programmeinstieg. |
| `build.clp` | Pfad | Alternative zu `build.sources`. Liest die Quelldateien in der dort angegebenen Reihenfolge. |
| `build.output` | Pfad | Ausgabeziel für den Build. Bei `build.clp` ist der Standard `build/<CLP-Dateiname>.ply` neben der CLP-Datei. Für `build.sources` ist das Feld Pflicht. |
| `build.includeDirectories` | Liste von Pfaden | Zusätzliche Include-Verzeichnisse in Suchreihenfolge. Standard ist die leere Liste. |
| `build.workingDirectory` | Pfad | Arbeitsverzeichnis des Compilers. Standard ist der Projektordner. |
| `build.warnings` | Boolesch | Aktiviert Compilerwarnungen. Standard ist `false`. |
| `run.workingDirectory` | Pfad | Arbeitsverzeichnis der Runtime. Standard ist der Projektordner. Relative Pfade für Anwendungsdaten beziehen sich beim Start auf dieses Verzeichnis. |
| `run.textMode` | Zeichenkette | Logisches Raster in Spalten × Zeilen. Standard ist `80x25`. Weitere Werte sind `80x43`, `80x50`, `132x25`, `132x43` und `132x50`. |
| `run.arguments` | Liste von Zeichenketten | Startparameter für `DOSPARAM()`, beispielsweise `["/T:NO"]`. Standard ist eine leere Liste. |

`build` ist ein Pflichtobjekt. `run` ist optional. [Projektloader](../plypper/project.py)

## CLP-Kompilierlisten

Eine CP437-kodierte `.CLP` enthält einen Quellpfad pro Zeile. Relative Pfade beziehen sich auf den Ordner der Liste. Plypper verarbeitet die Dateien in der angegebenen Reihenfolge und bestimmt daraus auch den Programmeinstieg. Leere Zeilen, DOS-Pfadtrenner und das DOS-Dateiendezeichen werden unterstützt.

```sh
python -m plypper compile --clp Altprojekt.CLP
python -m plypper run --clp Altprojekt.CLP
```

Standardmäßig entsteht `build/Altprojekt.ply` neben der CLP und das Programm läuft im Ordner der CLP. Eine dort liegende `plypper.project.json` liefert zusätzliche Include-Pfade, Warnungen und Arbeitsverzeichnisse. Wenn die Projektdatei dieselbe Liste in `build.clp` angibt, gilt auch ihr `build.output`. So hat bei mehreren CLP-Dateien im selben Ordner jede Liste ihr eigenes Standardziel.

## Druck- und Textdateien

`SET DEVICE TO PRINTER` leitet positionierte `@ … SAY`-Ausgaben in eine CP437-Datei um. Standardziel ist `<Programmname>.PRN` im Laufverzeichnis. `SET PRINTER TO` kann den Dateipfad setzen. Ausgaben behalten Seitenumbrüche und die von der Anwendung gelieferten Steuerzeichen. `SET ALTERNATE TO` und `SET ALTERNATE ON` schreiben die Ausgabe von `?` und `??` in eine Textdatei, wie es Clipper-Programme beispielsweise für INI-Dateien verwenden.

## Kompilierte Programme

Der Explorer-Befehl **Run** verwendet `python -m plypper run --artifact <Datei.ply>`. Für das Ausgabeziel einer Projektdatei übernimmt er deren Laufverzeichnis, Textmodus und Startparameter. Liegt neben dem Ordner `build` eine gleichnamige CLP-Liste, gelten deren Projekteinstellungen oder der Ordner der Liste. Eine eigenständige `.ply` startet aus ihrem eigenen Ordner.

Eine `.ply`-Datei enthält ein JSON-Objekt. Der Compiler schreibt es als ASCII und maskiert darin Zeichen außerhalb von ASCII mit JSON-Escapes.

| Feld | Bedeutung |
| --- | --- |
| `format` | Kennung `plypper-bytecode`. |
| `version` | Formatversion. Die Runtime liest Version 1 bis 5. Neue Builds mit Class(y) verwenden Version 5. |
| `classy` | Kennzeichnet ab Version 4 ein Programm mit aktiviertem Class(y)-Profil. |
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
| `DBFNTX` | DBT in 512-Byte-Blöcken. | NTX in 1.024-Byte-Seiten. Geprüft sind unter anderem zusammengesetzte Schlüssel, doppelte Schlüssel, absteigende Reihenfolge und eindeutige Indizes. [NTX-Dateiaustausch](../referenz/dos/fall02/README.de.md) · [Absteigende Indizes](../referenz/dos/fall39/README.de.md) |
| `DBFCDX` | FPT-Textmemos. | CDX in 512-Byte-Seiten. Geprüft sind strukturelle und separate CDX-Dateien, mehrere Tags, verschiedene Schlüsseltypen sowie eindeutige, absteigende und bedingte Tags. [FPT und CDX-Dateiaustausch](../referenz/dos/fall66/README.de.md) · [Separate CDX-Dateien](../referenz/dos/fall68/README.de.md) · [Bedingte Tags](../referenz/dos/fall69/README.de.md) |
| `DBFNDX` | DBT in 512-Byte-Blöcken. | Separate NDX-Dateien mit 512-Byte-Seiten. Geprüft sind doppelte und eindeutige Schlüssel, Ausdrücke, indizierte Suche und Dateiaustausch mit DOS. [Treiber und Kompatibilitätsstand](referenz/dbfndx.de.md) |
| `DBFMDX` | dBASE-IV-DBT mit längenkodierten Textmemos. | Produktions-MDX und separate MDX-Dateien mit benannten Tags. Geprüft sind Sortierung, Seek, bedingte Tags und Dateiaustausch mit DOS. [Treiber und Kompatibilitätsstand](referenz/dbfmdx.de.md) |
| `DBFMEMO` | FlexFile-3-Textmemos in DBV oder FPT über DBFNTX. | NTX mit DOS-Dateiaustausch und `DbSeek()`. [Treiber und Kompatibilitätsstand](referenz/dbfmemo.de.md) |
| `DBFBLOB` | Eigenständiger FlexFile-3-Speicher in DBV. | Direkte BLOB-Blöcke und Root-Daten. [BLOB-Funktionen und Dateiaustausch](referenz/dbfblob.de.md) |

Beim Wechsel zwischen Clipper und Plypper die Tabelle schließen und DBF, Memo- und Indexdateien gemeinsam kopieren. Lokale Plypper-Prozesse koordinieren Schreibzugriffe mit `.<Dateiname>.plypper-locks`. Für die Wiederherstellung nach einem Prozessabbruch verwendet Plypper `.<Dateiname>.plypper-journal`. Gemeinsame Zugriffe verschiedener Laufzeiten oder über eine Netzfreigabe brauchen eine eigene Abnahme. [Sperrtest](../tests/test_shared_database.py) · [Wiederanlauftests](../tests/test_database_commit.py)

### DBF importieren und exportieren

```clipper
USE BESTAND
APPEND FROM ZUGANG FIELDS ARTNR, MENGE FOR MENGE > 0
COPY TO AUSZUG FIELDS ARTNR, MENGE FOR MENGE > 0
```

`APPEND FROM` liest die Quelldatei in physischer Reihenfolge und schreibt in die aktuelle Arbeitsfläche. Felder werden nach Namen zugeordnet. Gleichnamige Felder müssen denselben Datentyp haben. Bei abweichenden Feldbreiten verwendet Plypper das Layout der Zieltabelle. Ein Import aus derselben gemeinsam geöffneten Datei ist auf die beim Start vorhandenen Datensätze begrenzt.

`COPY TO` folgt dem aktiven Index und dem Filter der aktuellen Arbeitsfläche. Mit `FIELDS` bestimmt die Liste auch die Spaltenreihenfolge der neuen Tabelle. Der Export übernimmt Datensätze und Memos. Die Indexdateien der Quelle gehören nicht zum Export. Plypper weist ein geöffnetes Ziel oder ein Ziel mit bereits vorhandener gleichnamiger CDX-Datei ab.

Beide Befehle können über `FOR`, `WHILE`, `NEXT`, `RECORD`, `REST` oder `ALL` einen Ausschnitt wählen. Die Dateinamen dürfen als Literal oder als Ausdruck in Klammern angegeben werden. Ohne Endung wird `.DBF` verwendet. Ohne `VIA` verwendet der Befehl den Treiber der aktuellen Arbeitsfläche. Ist DBFMEMO in der Arbeitsfläche oder als Standardtreiber gewählt, bestimmt `RddSetDefault()` den Treiber für den Transfer. Über `VIA "DBFNTX"` und `VIA "DBFCDX"` lassen sich DBT- und FPT-Textmemos beim Transfer umsetzen. [DBFNTX und Datensatzauswahl](../referenz/dos/fall97/README.de.md) · [DBFCDX, Memoaustausch und Fehlerobjekte](../referenz/dos/fall98/README.de.md)
