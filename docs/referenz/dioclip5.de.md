# DIOCLIP5.LIB für WCL 3.0 Fax/Telex

[English](dioclip5.md) · [DIOLIB52.LIB](diolib52.de.md)

Der Fax-/Telex-Linkplan aus WCL 3.0 bindet `DIOCLIP5.LIB` ein. Die beiden Archive `DIOCLIP5.LIB` und `DIOLIB52.LIB` exportieren dieselben 143 öffentlichen Symbole in denselben 15 Modulen. Drei davon sind interne C-Hilfssymbole. Beide Archive stellen die Rechnerfunktion als `ZeroRTrim()` bereit. SHA-256 von `DIOCLIP5.LIB` ist `7549d5ee1fc89e2b5c663fb5fee0a8885b9d95596bd15fa3c4ac4bfa918f42b2`. [DIOCLIP5-Inventar](../../referenz/dos/fall179/erwartet/EXPORTS.TXT) · [DIOLIB52-Inventar](../../referenz/dos/fall174/erwartet/EXPORTS.TXT)

Plypper stellt 61 Einstiegspunkte direkt bereit. Für die vollständige Schnittstelle bindet der Compiler die benötigten Module aus den zwölf lokalen PRG-Quellen unter `WCL30/DIOLIBNG.ORG` ein. Die C-Routinen kommen aus der Runtime. Der Bytecode speichert das Profil `dioclip5`. Programme mit Browse-Aufrufen liefern die Rückruffunktionen `SVFunc()` und `SVAlias()`.

```sh
python3 -m plypper compile --dioclip5-sources "$DIOLIB52_SOURCES" \
    -I "$DIO4CL53_ROOT/INCLUDE" -o anwendung.ply MAIN.PRG
python3 -m plypper run anwendung.ply
```

Der ursprüngliche Fax-/Telex-Linkplan zieht `DIOGETS.OBJ` separat hinzu. Die Prüfprogramme verwenden das Standard-GET-System der Clipper-5.3-Laufzeit. `Confirm()` verwendet die logische GET-Maske `@! Y`. Die Tests prüfen `y`, `n` und Escape sowie den Wert des Referenzarguments. Der Fax-/Telex-Menütest lädt das unveränderte `FTSMLOAD.PRG` und hält beim Aufruf von `FTS11` das Bildschirmbild fest. Datenübertragung über Faxmodem oder Telex und die separat gelinkte DIOGETS-Fassung wurden in diesen Tests nicht ausgeführt. [Menütest](../../referenz/dos/fall183/README.de.md) · [Rückfrage und Datensätze](../../referenz/dos/fall184/README.de.md)

## DOS-Vergleiche

| Fall | Geprüftes Verhalten |
| --- | --- |
| [179](../../referenz/dos/fall179/README.de.md) | Exportinventar, verschachtelte Fenster und neun vollständige VGA-Textbilder |
| [180](../../referenz/dos/fall180/README.de.md) | Menüarrays, Prüfsumme, Num Lock und Wiederherstellung der Cursorposition |
| [181](../../referenz/dos/fall181/README.de.md) | Alle Archivmodule in der Blinker-Map, Rechner, `ZeroRTrim()`, DBF und `ReadExit()` |
| [182](../../referenz/dos/fall182/README.de.md) | Einfügeanzeige während und nach der Eingabe |
| [183](../../referenz/dos/fall183/README.de.md) | Originaler Fax-/Telex-Menübaum, Aufruf des ersten Eintrags und Menüende |
| [184](../../referenz/dos/fall184/README.de.md) | Ja/Nein-Rückfrage, Schnellpfad für freigegebene Eingaben, Datums- und Dateinamenformat, DBF-Änderungen |
| [185](../../referenz/dos/fall185/README.de.md) | `DIOEdit()`, `DIOHelp()`, `GetChoice()`, DBF-Browse und Standard-GET |
| [186](../../referenz/dos/fall186/README.de.md) | `S_Header()` ohne Seitentitel, Seitenzähler und rohe Druckbytes in einer Datei |
| [187](../../referenz/dos/fall187/README.de.md) | Standarddrucker, interaktive Auswahl und Abbruch, Drucksteuerung, Seitenkopf, Reset und Wiederherstellung |

Die frischen Läufe verwenden CA-Clipper 5.3, Blinker und DOSBox-X. Für den vollständigen Druckauftrag übersetzt der Runner die älteren `PRow()`- und `PCol()`-Opcodes des archivierten Druckmoduls für diese Laufzeit. Das erklärt den Stillstand des unveränderten Objekts bei `SetPrint()`. Plypper liest die Dateinamen aus den Makros in `SET INDEX TO` und `SET PRINTER TO`, behält die Druckposition beim Wechsel der Ausgabedatei bei und sendet beim Sprung auf eine frühere Zeile Form Feed und Wagenrücklauf. [Drucktest und Referenzaufbau](../../referenz/dos/fall187/README.de.md)

| Variable | Lokaler Pfad |
| --- | --- |
| `DIOCLIP5_LIB` | `WCL31/DIOLIB/SPLITLIB/DIOCLIP5/DIOCLIP5.LIB` |
| `DIOLIB52_SOURCES` | `WCL30/DIOLIBNG.ORG` |
| `FTS30_SOURCE` | `WCL30/FAXTELEX.ORG` mit `FTSMLOAD.PRG` |
| `DIO4CL53_ROOT` | Gemeinsame Installation mit `INCLUDE/` und den Hilfsbibliotheken in `LIB/` |
| `DOSBOX_X` | DOSBox-X für den frischen Vergleich |

```sh
python3 referenz/programm.py fall179 fall180 fall182
python3 referenz/programm.py fall181 fall183 fall184 fall185 fall186 fall187
python3 referenz/programm.py --dos fall179 fall180 fall181 fall182 fall183 fall184 fall185 fall186 fall187
```

Die erste Zeile verwendet gespeicherte Ergebnisse und benötigt keine Originalinstallation.
