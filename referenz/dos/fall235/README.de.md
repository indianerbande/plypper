# Fall 235 · CLIPPER.LIB · CDX-Schlüssel, Reihenfolge und Scopes

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test vergleicht Schlüsseltypen, -breiten und -werte, den Wechsel auf absteigende Reihenfolge, Scopes für aktive und namentlich gewählte Tags sowie das Springen zum nächsten oder vorherigen unterschiedlichen Schlüssel. Er prüft logische und ungefilterte Zählungen und Positionen bei Filtern, Scopes und gelöschten Sätzen. Beide Abfragen zählen auch die Sätze, die beim Navigieren durch `SET DELETED ON` ausgeblendet sind. Für einen bedingten Index vergleicht er die Zahl der aufgenommenen Schlüssel während des Aufbaus bei zwei Callback-Intervallen.

Der geprüfte CDX-Treiber von CA-Clipper 5.3 liefert bei `DBOI_KEYTYPE` einen numerischen Item-Typ. `DBOI_POSITION` liest die Position auch bei einem vierten Argument. Die geprüften Operationen für Codeblock, Nachkommastellen, Sperren und globale Einstellungen liefern `.F.`. Für `DBOI_OPTLEVEL` wertet Plypper einfache Vergleichsfilter und logische Verknüpfungen anhand der eingebundenen Tags aus.

`python3 referenz/programm.py fall235` vergleicht mit der Aufzeichnung. Mit `--dos` läuft das Original erneut.
