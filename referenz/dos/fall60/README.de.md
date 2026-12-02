# Fall 60 – Class(y)-Instanzen und Nachrichten

[English](README.md)

Drei PRGs prüfen den Class(y)-Dialekt mit getrennten Instanzen,
Konstruktoren, Methodenaufrufen, geschützten und privaten Methoden
sowie einfacher Vererbung. Die Ausgabe enthält außerdem Vergleiche
der Objektidentität, Nachrichten wie `ClassName` und `Perform()`
und die Änderung eines per Referenz übergebenen Parameters.

31 Ausgabezeilen stimmen mit CA-Clipper 5.3 Intl., Class(y) 2.4b
und Blinker 6 im Real Mode überein.

```sh
python3 referenz/programm.py fall60
python3 referenz/programm.py --dos fall60
```

Für den ersten Befehl reichen die gespeicherten Ausgaben. Der frische
DOS-Lauf verwendet lokale Installationen von Class(y) und Blinker 6.
Die Pfade lassen sich über `CLASSY_ROOT` und `BLINKER6_ROOT` angeben.
[DOS-Einrichtung](../README.de.md#classy-und-blinker-6)
