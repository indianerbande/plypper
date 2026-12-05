# Fall 208 · BASECLS · Gemeinsame DBF in zwei Sitzungen

[English](README.md) · [BASECLS-Referenz](../../../docs/referenz/basecls.de.md)

Zwei Prozesse öffnen dieselbe DBF und ihren NTX-Index über `Dbf()` im Mehrbenutzermodus. Der erste Prozess sperrt Satz 1. Der zweite kann diesen Satz und die ganze Tabelle zunächst nicht sperren. Er sperrt und ändert stattdessen Satz 2. Nach Commit und Freigabe lesen beide Prozesse die Änderung des jeweils anderen mit `Reread()` und `Seek()`. Danach kann der zweite Prozess die Tabelle sperren.

Der Vergleich prüft beide Ablaufprotokolle, Programmstatus und den Inhalt der DBF. Beim frischen Lauf verwenden zwei gleichzeitig laufende DOSBox-X-Instanzen dasselbe Verzeichnis. Die Programme synchronisieren ihre Schritte über zwei Signaldateien.

```sh
python3 referenz/basecls_runtime.py shared
python3 referenz/basecls_runtime.py --dos shared
```
