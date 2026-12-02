# Case 58 — Logical Tools settings

[Deutsch](README.de.md)

Eight CSET switches share their values with the corresponding Clipper commands. `CSETALL()` saves a 21-character state and returns the previous state when restoring. Century display, input mode, and database options take effect immediately after restoration. Decimal places and the default directory keep their current values.

Plypper implements the eight verified switches in this profile. It preserves the other characters when saving and restoring the profile. All 33 output lines match CA-Clipper 5.3 Intl. and Tools 3.0 US/Canada.

```sh
python3 referenz/programm.py fall58
python3 referenz/programm.py --dos fall58
```
