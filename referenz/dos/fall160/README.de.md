# Fall 160 · Menüvergleich zwischen REICOM und RCOOP

[English](README.md)

Der Runner übersetzt dasselbe Clipper-Programm und linkt es einmal mit REICOM.LIB und einmal mit RCOOP.LIB. Die 44 öffentlichen Symbole von REICOM gleicht er mit der Blinker-Linkerkarte ab. Auf dem Host führt er denselben Bytecode mit beiden Bibliotheksprofilen aus. [Prüfprogramm](CHECK.PRG) · [Linkerdatei](programm.lnk) · [REICOM-Exporte](erwartet/EXPORTS.TXT)

| Routine | Was der Vergleich misst |
| --- | --- |
| `MenuColor()` | Rückgabe und per Referenz geänderte Zeichenfolge, einschließlich des Leerzeichens anstelle des Pluszeichens in der invertierten Farbe. Die Eingaben umfassen ein einzelnes Farbpaar, ausgelassene Farbpositionen, eine Vordergrundfarbe ohne Schrägstrich und eine leere Zeichenfolge. |
| `PopUp()` | Pfeil abwärts überspringt den Trennstrich zwischen „One“ und „Three“. Eingabe liefert Position 3. Der Test erfasst verschobene Koordinaten, aufgefüllten Titel, Cursorposition, Farbsatz und das sichtbare Menü bei abgeschalteter Wiederherstellung. Ein zweiter Aufruf mit Standardwerten stellt den ursprünglichen Hintergrund wieder her. |
| `PopUp2()` | Die Vorauswahl liegt auf dem zweiten Eintrag. Escape liefert 0. Der Test prüft das Endbild der aufwärts laufenden Animation, den gekürzten Farbparameter, die Koordinaten und die Cursorposition. Mit den Standardwerten wählt Eingabe den einzigen Eintrag und der Hintergrund wird wiederhergestellt. |

F2 ruft im geöffneten Menü eine Tastenfunktion auf. Sie zeichnet die hervorgehobene Auswahl, den Cursor und die Aufrufstelle auf. **Die an die Tastenfunktion gemeldete Quellzeile unterscheidet sich**. REICOM meldet `POPUP(128)` und `POPUP2(229)`, RCOOP meldet `POPUP(103)` und `POPUP2(204)`. Die übrigen 49 Ausgabezeilen stimmen überein. Alle vier Bildschirmaufnahmen mit 80×25 Zellen stimmen einschließlich der VGA-Farbattribute bytegenau überein. [REICOM-Ausgabe](erwartet/RESULT.TXT) · [RCOOP-Ausgabe](erwartet/RCOOP.TXT) · [Bildschirmaufnahmen](erwartet/MENUS.BIN)

`python3 referenz/programm.py fall160` vergleicht beide Profile mit den gespeicherten Ergebnissen. Für einen frischen DOS-Lauf `REICOM_ROOT` und `RCOOP_ROOT` auf die jeweiligen Originalinstallationen setzen und `--dos` ergänzen. Der Runner speist Scan-Codes ein, da beide Menüs den Clipper-Tastaturpuffer beim Öffnen leeren.
