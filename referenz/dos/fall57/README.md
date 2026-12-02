# Case 57 — Screen colors and text files

[Deutsch](README.de.md)

The program checks `COLORWIN()` and `COLORREPL()` on regions with several color attributes. `SCREENFILE()` saves characters and attributes. The test checks appending, writing at a file offset, and truncating. `FILESCREEN()` can restore partial contents. If the file ends with an unpaired character byte, that cell keeps its previous color attribute.

The tested VGA driver saves and loads a 25 × 80 region of characters and attributes, totaling 4,000 bytes. `SETMODE(50, 80)` leaves that file size unchanged. Loading preserves rows from index 25 onward. All 29 output lines match CA-Clipper 5.3 Intl. and Tools 3.0 US/Canada.

```sh
python3 referenz/programm.py fall57
python3 referenz/programm.py --dos fall57
```
