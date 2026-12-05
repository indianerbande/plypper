# Fall 248 · CLIPPER.LIB · Alert-Dialog und Tastenauswahl

[English](README.md) · [Unterstützung der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test liefert dem CA-Clipper-Dialog zeitgesteuerte BIOS-Tastendrücke. Er prüft die Standardschaltfläche, die Navigation vorwärts und rückwärts, Tab, die Auswahl per Anfangsbuchstabe, Eingabe, Leertaste und Esc. Hinzu kommen die Begrenzung auf vier Optionen, die Optionennummern in einem gemischten Array, ungültige Meldungen und das Leeren des Tastaturpuffers beim Öffnen.

Plypper zeigt einen zentrierten Textdialog. Der Vergleich prüft die Rückgabe und die wiederhergestellten Bildschirmbytes, die Cursorposition, die Cursorform und die Farbeinstellung nach dem Schließen.

Mit `python3 referenz/programm.py fall248` gegen die Aufzeichnung testen. `--dos` startet zusätzlich das Original.
