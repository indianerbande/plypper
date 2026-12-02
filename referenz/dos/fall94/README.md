# Case 94 — Search, replacement, timers, and Class(y) visibility

[Deutsch](README.de.md)

The program writes 52 test lines. The string cases include embedded null bytes and CP437 characters, and argument errors from `AT()` and `STRTRAN()`. The timer is checked before initialization, at startup, after expiration, and on restart. `VISIBLE:` makes an instance field, an instance method, and a class method accessible from outside.

```sh
python3 referenz/programm.py --dos fall94
```
