# Case 138 — Clipper Tools keyboard input

[Deutsch](README.de.md)

The program runs against Clipper 5.3 and CT 3.0b. It compares all 87 result lines and the binary quit file written when the program exits. Case [142](../fall142/README.md) runs separately because including CT.CH changes the application's keyboard encoding.

| Operation | Behavior observed under DOS |
| --- | --- |
| BIOS input | `KBDEMULATE()` accepts 15 words and returns the number left over. Each word contains the character byte followed by the scan byte. `SCANKEY()` reads an untranslated BIOS word. |
| Translation | `SETKXLAT()` maps one word or blocks it with −1. `GETKXTAB()` saves pairs of little-endian words. `SETKXTAB()` restores complete pairs and discards a trailing partial pair. |
| Input history | Translated BIOS words appear in `KEYREAD()`. Words injected by `KEYSEND()` bypass translation and history. `DSETQFILE(.T.)` writes the history to the filename selected by `SETQNAME()` on normal exit. |
| Timed input | `KEYSEC()` schedules a key in seconds or in DOS ticks (negative delay). `KEYTIME()` uses the local clock. Three timer ticks accumulate during `MILLISEC()`; a timer can also complete `GETINPUT()`. The interrupted `INKEYTRAP()` reports KEYSEC, INKEYTRAP and line zero through `LASTKFUNC()`, `LASTKPROC()` and `LASTKLINE()`. |
| Keyboard traps | `TRAPANYKEY()` can consume a BIOS word. `TRAPINPUT()` observes an input request. `TRAPSHIFT()` observes a selected lock-state change. Registrations return the previous procedure name and empty calls remove them. |
| Lock status | `KSETINS()`, `KSETNUM()` and `KSETCAPS()` change the virtual keyboard flags. `KBDSTAT()` exposes the bitmask and `SHOWKEY()` displays the configured on/off text. |

Plypper models the enhanced DOS keyboard reported by the reference run. Scan codes from emulated BIOS input are exact. A host terminal supplies decoded key events, so the physical layout and distinctions between left and right modifier keys depend on its input protocol. Hardware lock LEDs, typematic rate and speaker behavior depend on the host. CTKBD.CH supplies the status bits and CTSCAN.CH the packed key constants. During `GETINPUT()` a trap sees input mode 9; after the call it sees zero. The flags and registered traps belong to the running program. An alarm driven by the host clock is tested separately across midnight. DOSBox-X accepted the same alarm settings; it delivered no RTC alarm interrupt during the measured wait. The external DOS video interrupt queried by `DSETWINDOW()` is inactive in this case.

```sh
python3 referenz/programm.py fall138
python3 referenz/programm.py --dos fall138
```
