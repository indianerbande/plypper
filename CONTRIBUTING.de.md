# Zu Plypper beitragen

[English](CONTRIBUTING.md)

Ein kleines PRG, das sich in Plypper anders verhält als im Original, ist bereits ein guter Beitrag. Du kannst auch ein How-to ergänzen, eine Referenz präzisieren oder eine weitere Variante eines Befehls umsetzen. [Issue melden](https://github.com/indianerbande/plypper/issues/new/choose) · [Dokumentation](docs/README.de.md)

## Eine Kompatibilitätslücke beschreiben

- Nenne die Plypper-Version oder den Commit, das Betriebssystem, die Python-Version und gegebenenfalls die Clipper- oder Bibliotheksversion.
- Gib das kleinste selbst geschriebene PRG an, das den Unterschied zeigt. Bei Datenbankproblemen helfen eine kleine künstliche DBF und die Schritte zu ihrer Erzeugung.
- Zeige den erwarteten und den beobachteten Ablauf. Wenn ein DOS-Vergleich vorliegt, nenne die verwendete Variante und die Ausgabe.
- Für Originalprogramme, Handbücher und Installationsmedien genügt eine Quellenangabe. Veröffentliche nur Dateien, die du weitergeben darfst.

## Code und Doku gemeinsam ändern

Wenn du einen Befehl, eine Funktion oder eine Syntaxvariante implementierst oder ihr Verhalten änderst, aktualisiere die zugehörige [Referenz](docs/README.de.md) auf Deutsch und Englisch im selben Pull Request. Beschreibe die tatsächlich unterstützte Syntax, Parameter, Rückgabewerte und sichtbare Grenzen. Verlinke einen Referenzfall oder ein lauffähiges Beispiel für das neue Verhalten. Ergänze in beiden Sprachen ein passendes [How-to](README.de.md#referenz-und-how-tos), wenn sich der darin gezeigte Ablauf ändert oder ein neues Rezept sinnvoll ist.

Die englische Fassung verwendet den Markdown-Dateinamen ohne Sprachzusatz. Lege die deutsche Fassung als `.de.md` daneben und verlinke beide Seiten miteinander.

Schreibe die Erläuterungen und Beispiele für Plypper selbst. Halte PRG-Dateien in CP437 und Markdown in UTF-8. Wenn bisher nur der Compilerlauf geprüft ist, beschreibe den Nachweis entsprechend. Für eine Aussage über DOS-Kompatibilität gib an, was mit welcher Originalversion verglichen wurde.

## Änderungen lokal prüfen

Führe die Prüfungen im Projektstamm mit Python 3.10 oder neuer aus.

```sh
python -m unittest discover -s tests -v
python referenz/plattform.py
```

Der Paketierungstest verwendet optional PyInstaller. Die portablen Referenztests verwenden gespeicherte DOS-Sollwerte. Ein einzelner Fall lässt sich etwa mit `python referenz/programm.py fall99` prüfen. Bei Fall 56 kann das Host-Dateisystem eine andere Reihenfolge als DOS liefern. Für frische Vergleiche bleiben die Originalwerkzeuge in deiner lokalen Installation. [DOS-Tests und Einrichtung](referenz/dos/README.de.md) · [Tools-Dateisuche](docs/referenz/clipper-tools.de.md#dateien-und-verzeichnisse)

Baue und starte geänderte Beispielprogramme zusätzlich über den im How-to dokumentierten Einstieg. Für Änderungen an der IDE stehen die Build-Schritte im [README](README.de.md#desktop-ide).

## Einen Pull Request eröffnen

Beschreibe kurz das neue Verhalten und die geprüften Varianten. Gib auch bekannte Abweichungen und die verwendeten Testbefehle an. Ein Wheel und ein Windows-Setup können aus dem geprüften Stand gebaut werden. [Installation und Paketierung](README.de.md#toolchain-installieren-und-verwenden)
