# Fall 229 · CLIPPER.LIB · Explizite RDD-Registrierung

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der DOS-Testlauf entnimmt der lokalen `CLIPPER.LIB` die Treiberobjekte `SDFDYN` und `DELIMDYN` und linkt sie in das Testprogramm ein. So stehen die Implementierungen zur manuellen Registrierung bereit.

Der Test prüft den Vorgabetreiber bei `ANNOUNCE RDDSYS`, die Registrierung mit kleingeschriebenem Namen und nachgestelltem Leerzeichen, den Rückgabewert `NIL` und das Ausblenden versteckter Treiber. Er erfasst auch das Verhalten des Originals bei einem leeren Treibernamen.

`python3 referenz/programm.py fall229` vergleicht mit der Aufzeichnung. Mit `--dos` wird das Original erstellt und ausgeführt.
