# Case 60 — Class(y) instances and messages

[Deutsch](README.md)

Three PRGs exercise the Class(y) dialect with independent instances, constructors, method calls, protected and private methods, and single inheritance. The output also covers object identity comparisons, messages such as `ClassName` and `Perform()`, and a change to an argument passed by reference.

All 31 output lines match CA-Clipper 5.3 Intl., Class(y) 2.4b, and Blinker 6 in real mode.

```sh
python3 referenz/programm.py fall60
python3 referenz/programm.py --dos fall60
```

The first command only needs the recorded output. A fresh DOS run uses local installations of Class(y) and Blinker 6. Specify their paths with `CLASSY_ROOT` and `BLINKER6_ROOT`. [DOS setup](../README.en.md#classy-and-blinker-6)
