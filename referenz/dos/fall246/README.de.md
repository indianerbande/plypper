# Fall 246 · CLIPPER.LIB · Standardausgabe und Diagnosekanal

[English](README.md) · [Unterstützung der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test erfasst `OutStd()` auf DOS-Handle 1 und `OutErr()` auf Handle 2. Ein kleines DOS-Startprogramm leitet Handle 2 nach `STDERR.LOG` um. Die Shell schreibt Handle 1 nach `RUN.LOG`. Der Vergleich prüft beide Ausgaben bytegenau, einschließlich der Leerzeichen zwischen Argumenten, des vom Programm ausgegebenen CRLF, eines eingebetteten NUL und der CP437-Zeichen. Er prüft außerdem die Rückgabe von `NIL` und die Alternativdatei bei aktivem `SET CONSOLE OFF` und `SET ALTERNATE ON`.

Bei umgeleiteten Ausgaben schreibt Plypper CP437. Im IDE-Textpanel schreibt `OutStd()` ins Textraster. `OutErr()` bleibt auf dem Diagnosekanal.

Mit `python3 referenz/programm.py fall246` gegen die Aufzeichnung testen. `--dos` startet zusätzlich das Original.
