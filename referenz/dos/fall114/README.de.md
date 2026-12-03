# Fall 114 – SuperClass-Methodenschutz

[English](README.md)

Eine Methode einer abgeleiteten Klasse versucht, auf einer Instanz der Basisklasse eine geschützte Methode aufzurufen. Der Fehlerblock protokolliert das leere Subsystem, die leere Operation und den Subcode 0 des Originalfehlers. Das Programm endet mit Status 1 vor `RECOVER` und vor der Ausführung der Exit-Prozedur. [SuperClass-Referenz](../../../docs/referenz/superclass.de.md) · [DOS-Installation für den Vergleich](../fall99/README.de.md)

```sh
python referenz/programm.py fall114
SUPERCLASS_ROOT=/pfad/zur/installation python referenz/programm.py --dos fall114
```
