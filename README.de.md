<h1><img src="docs/assets/plypper-logo.png" alt="Plypper" width="600"></h1>

[English](README.md)

Plypper bringt CA-Clipper-5.3-Programme auf heutige Rechner. Der Compiler übersetzt PRG-Quellen zu plattformunabhängigem Bytecode. Die Runtime führt ihn aus, öffnet DBF-Dateien und bildet Clipper-Textoberflächen nach. Die optionale Desktop-IDE bietet Projektbuilds, ein Ausgabefenster und einen Debugger.

Das Projekt ist in aktiver Entwicklung. Unterstützt sind dokumentierte Teile von CA-Clipper 5.3, Clipper Tools 3, Class(y) 2.4b, SuperClass und Flipper 5.0. Wenn du ein altes Programm wieder zum Laufen bringst, helfen uns kleine Beispiele für noch fehlende Befehle und Abweichungen. [Kompatibilitätsprofile](docs/clipper-syntax.de.md) · [MIT-Lizenz](LICENSE)

[Dokumentation](docs/README.de.md) · [How-tos](#referenz-und-how-tos) · [Mitwirken](CONTRIBUTING.de.md) · [Issue melden](https://github.com/reitboeck/plypper/issues/new/choose)

## Erstes Projekt ausführen

Du brauchst Python 3.10 oder neuer. Klonen, bauen und starten geht direkt im Terminal.

```sh
git clone https://github.com/reitboeck/plypper.git
cd plypper
python -m plypper compile --project beispiele/einstieg/plypper.project.json
python -m plypper run --project beispiele/einstieg/plypper.project.json
```

Das Programm berechnet den Bestellwert von drei Artikeln zu je 12,50. Im Terminal erscheint `Bestellwert: 37.50`. Die Hauptprozedur ruft eine Funktion aus einem zweiten PRG-Modul auf. Die Projektdatei gibt die Reihenfolge der Quellen und den Pfad zur Ausgabe `einstieg.ply` vor. [Hauptprozedur](beispiele/einstieg/main.prg) · [Bestellfunktion](beispiele/einstieg/bestellung.prg) · [Projektdatei](beispiele/einstieg/plypper.project.json)

## Referenz und How-tos

| Bereich | Referenz | Beispiel zum Nachbauen |
| --- | --- | --- |
| CA-Clipper 5.3 | [Befehle](docs/referenz/clipper-befehle.de.md) · [Funktionen](docs/referenz/clipper-funktionen.de.md) | [Eine DBF anlegen, indizieren und exportieren](docs/howtos/clipper-dbf.de.md) |
| Clipper Tools 3 | [Befehle und Funktionen](docs/referenz/clipper-tools.de.md) | [Eine Teileliste aufbereiten](docs/howtos/tools-text.de.md) |
| TPC.LIB | [Laufzeitprofil und Funktionsliste](docs/referenz/tpc.de.md) | [INI-Dateien und Übertragungspakete prüfen](referenz/dos/fall144/README.de.md) |
| OOP.LIB | [OOP-Profil und 62 Exporte](docs/referenz/oop.de.md) | [Eingabe im Lagerfilter von Plischka prüfen](referenz/dos/fall148/README.de.md) |
| RCOOP.LIB | [RCOOP-Profil und 174 Exporte](docs/referenz/rcoop.de.md) | [DBF und NTX mit DOS austauschen](referenz/dos/fall155/README.de.md) |
| REICOM.LIB | [REICOM-Profil und 44 Exporte](docs/referenz/reicom.de.md) | [PopUp mit beiden DOS-Bibliotheken vergleichen](referenz/dos/fall160/README.de.md) |
| DIO4CL53.LIB | [DIO-Profil und 153 Einstiegspunkte](docs/referenz/dio4cl53.de.md) | [Benannte Fenster mit DOS vergleichen](referenz/dos/fall164/README.de.md) |
| DIO4CL52.LIB | [DIO-Profil und 158 Einstiegspunkte](docs/referenz/dio4cl52.de.md) | [Benannte Fenster mit DOS vergleichen](referenz/dos/fall168/README.de.md) |
| DIOLIB52.LIB (WCL 3.0) | [DIO-Profil und 140 Einstiegspunkte](docs/referenz/diolib52.de.md) | [Benannte Fenster mit DOS vergleichen](referenz/dos/fall174/README.de.md) |
| DIOCLIP5.LIB (Fax/Telex) | [DIO-Profil und 140 Einstiegspunkte](docs/referenz/dioclip5.de.md) | [Fax-/Telex-Menü mit DOS vergleichen](referenz/dos/fall183/README.de.md) |
| Flipper 5.0 | [VGA, Palette und Eingabe](docs/referenz/flipper.de.md) | [Ein VGA-Muster zeichnen](docs/howtos/flipper-vga.de.md) |
| Class(y) 2.4b | [Klassen und Nachrichten](docs/referenz/classy.de.md) | [Einen Zähler mit Unterklasse schreiben](docs/howtos/classy-zaehler.de.md) |
| SuperClass | [Headerbefehle und Laufzeit](docs/referenz/superclass.de.md) | [Ein Konto und eine Bonusklasse bauen](docs/howtos/superclass-konto.de.md) |
| BASECLS.LIB | [Klassen und Kompatibilitätsstand](docs/referenz/basecls.de.md) | [Punkte und Container gegen DOS vergleichen](referenz/dos/fall188/README.de.md) |
| DBFNDX.LIB | [Treiber und Kompatibilitätsstand](docs/referenz/dbfndx.de.md) | [DOS-Vergleich](referenz/dos/fall209/README.de.md) |
| DBFMDX.LIB | [Treiber und Kompatibilitätsstand](docs/referenz/dbfmdx.de.md) | [DOS-Vergleich](referenz/dos/fall211/README.de.md) |
| DBFMEMO.LIB | [Treiber und Kompatibilitätsstand](docs/referenz/dbfmemo.de.md) | [DOS-Vergleich](referenz/dos/fall213/README.de.md) |
| DBFBLOB.LIB | [BLOB-Funktionen und Dateiaustausch](docs/referenz/dbfblob.de.md) | [DOS-Vergleich](referenz/dos/fall215/README.de.md) |
| DBXSTORE.LIB | [DBX-Dateien und Kompatibilitätsstand](docs/referenz/dbxstore.de.md) | [DOS-Vergleich](referenz/dos/fall217/README.de.md) |
| CLIPPER.LIB / EXTEND.LIB | [Bibliotheksfunktionen und DOS-Abdeckung](docs/referenz/ca-clipper.de.md) | [DOS-Vergleich](referenz/dos/fall219/README.de.md) |
| OBJECTDB.LIB | [Profil und Kompatibilitätsstand](referenz/dos/objectdb/README.de.md) | [DOS-Vergleich](referenz/dos/objectdb/TRANSACT.PRG) |

## Toolchain installieren und verwenden

```sh
python -m pip install .
plypper compile -w -o einstieg.ply beispiele/einstieg/main.prg beispiele/einstieg/bestellung.prg
plypper run einstieg.ply
```

Die Installation richtet das Kommando `plypper` ein und bringt die Standard-Header mit. Mit `python -m pip wheel --no-deps --wheel-dir dist .` lässt sich ein Wheel für die Python-Installation auf einem anderen Rechner erstellen.

`compile --project` und `run --project` suchen im aktuellen Verzeichnis nach `plypper.project.json`. Ein zusätzlich angegebener Dateipfad lädt das Projekt von einem anderen Ort. Beim Build überschreibt `-o` den Ausgabepfad aus der Projektdatei, `-I` ergänzt die Include-Suche und `-w` aktiviert Warnungen. Relative Pfade dieser CLI-Optionen beziehen sich auf das Aufrufverzeichnis. [Projektdatei, Bytecode, Diagnosen und DBF-Dateiaustausch](docs/formate.de.md)

## Desktop-IDE

Die Theia-Anwendung auf Electron liegt in `ide/`. Der Windows-Build verwendet Node.js 22 ab 22.12 und die Visual Studio Build Tools mit der C++-Desktop-Workload. Aus dem Checkout verwendet die IDE dessen Toolchain. Sie startet `python` unter Windows und `python3` unter macOS und Linux. `PLYPPER_PYTHON` setzt bei Bedarf einen anderen Interpreter.

```sh
cd ide
npm ci
npm run build
npm start
```

In der IDE mit **File → Open Project Folder** den Ordner `beispiele/einstieg` öffnen und als vertrauenswürdig bestätigen. Die IDE öffnet und speichert `.PRG`, `.PRC`, `.CH` und `.CLP` in CP437. Sie hebt Clipper- und Class(y)-Syntax hervor und meldet Zeichen außerhalb der Codepage.

- **Project → Build Project** (`F9`) speichert und baut das Projekt. Ein Klick auf einen Eintrag in **Project → Problems** öffnet die gemeldete Quellzeile.
- **Project → Build and Run** (`Strg+F9`) startet den Build und öffnet **Clipper Text**. Nach dem Ende bleibt die Ausgabe sichtbar. **Stop** oder das Schließen des Fensters beendet einen laufenden Prozess.
- Im Explorer bietet der Rechtsklick auf eine `.CLP`-Datei **Compile** und **Compile and Run** an. Beide Befehle kompilieren und linken die Quellen in der Reihenfolge der Liste. **Compile and Run** startet das Ergebnis nach erfolgreichem Linken in **Clipper Text**. [CLP-Dateien und Projekteinstellungen](docs/formate.de.md#clp-kompilierlisten)
- Der Rechtsklick auf eine `.ply`-Datei bietet **Run** an. Die IDE startet die ausgewählte Bytecode-Datei direkt in **Clipper Text**. [Laufverzeichnis und Startparameter](docs/formate.de.md#kompilierte-programme)
- Einen Haltepunkt an der Zuweisung an `nSumme` setzen und mit **Debug → Debug Project** (`F5`) starten. Unter **Variables → Locals** stehen `nAnzahl` und `nPreis`. Mit `F11` lässt sich in `Bestellwert()` wechseln, mit `Umschalt+F11` zurückkehren und mit `F10` zur nächsten Zeile im aktuellen Aufruf gehen. [Haltepunkt im Beispiel](beispiele/einstieg/main.prg#L6)

Unter Windows x64 erzeugt `npm run package:windows` nach `npm ci` ein unsigniertes Setup unter `ide/dist/`. Das Setup installiert pro Benutzer und enthält den Python-Interpreter für Compiler, Runtime und Debugger.

## Textfenster und eigenständige Programme

```sh
plypper run --window --text-mode 132x50 einstieg.ply
```

Das Tk-Textfenster benötigt Tkinter. Das Standardraster hat 80 × 25 Zeichen. Verfügbar sind 80 und 132 Spalten mit je 25, 43 oder 50 Zeilen. Die Fenstergröße ändert die Skalierung. `SETMODE(nZeilen, nSpalten)` wechselt das logische Raster im Programm. In der IDE wechselt **Text resolution** das Raster beim nächsten Warten auf eine Taste. [Textbildschirm und Protokoll](docs/textbildschirm.de.md)

```sh
python -m pip install ".[bundle]"
plypper bundle einstieg.ply --name MeinProgramm
```

Der Build erzeugt auf Windows eine EXE und auf macOS ein App-Bundle unter `dist/`. Das Paket enthält Bytecode, Python und Plypper. Es wird auf dem jeweiligen Zielbetriebssystem gebaut. Windows verwendet standardmäßig eine Konsole. `--window` verwendet ein Tk-Fenster wie die macOS-App. Für die öffentliche Verteilung einer macOS-App mit Gatekeeper sind Signatur und Notarisierung separate Schritte. [Plattformdetails von PyInstaller](https://pyinstaller.org/en/stable/usage.html#building-macos-app-bundles)

DBF-Dateien und weitere Anwendungsdaten werden separat bereitgestellt. Relative Pfade beziehen sich auf das Startverzeichnis. Startet macOS die App im Wurzelverzeichnis, verwendet sie `~/Library/Application Support/MeinProgramm`.

## Tests lokal ausführen

```sh
python referenz/plattform.py
python -m unittest discover -s tests -v
```

Der erste Befehl vergleicht mit gespeicherten DOS-Sollwerten. Auf manchen Host-Dateisystemen kann die Suchreihenfolge in Fall 56 abweichen. Der zweite prüft unter anderem Mehrbenutzerzugriff, Wiederanlauf, Textfenster und Debugging. Unter Linux kann der Fenstertest mit `xvfb-run -a python -m unittest discover -s tests -v` laufen.

Frische Vergleiche gegen das Original sind optional und verwenden separat bereitgestellte lokale DOS-Werkzeuge. [DOS-Referenzfälle und Einrichtung](referenz/dos/README.de.md)

[Beiträge zur Toolchain, zu Referenzfällen und Dokumentation](CONTRIBUTING.de.md)
