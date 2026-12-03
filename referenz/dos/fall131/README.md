# Case 131 · Flipper CAD

[Deutsch](README.de.md)

Checks layer allocation, object descriptions and vectors, marking, pointer hits, copying and the clipboard. `FROMDOS.CAD` and `FROMHOST.CAD` hold a group containing an arc with two radii, text and a polyline. They were saved separately by original Flipper and by Plypper. The host test regenerates the host drawing. The reference reads both files and splits the group.

```sh
python3 referenz/programm.py fall131
```

The fresh DOS run uses the toolchain documented in case 125 and checks both files with the original library. [Toolchain](../fall125/README.md) · [Output](erwartet/RESULT.TXT) · [CAD reference](../../../docs/referenz/flipper-cad.md)
