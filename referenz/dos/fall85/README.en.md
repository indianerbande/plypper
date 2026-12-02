# Case 85 — Automatic base method calls

[Deutsch](README.md)

Adding `, ()` or `, (Arguments)` to a `METHOD` definition calls the base method of the same name before the method body. A clause such as `, MethodName(Arguments)` calls a different base method. The method runs on the same instance. The case checks the implicit base initializer, empty and computed argument lists, call order, and `BasicNew()` without initialization.

All seven output lines, compiler diagnostics, and program exit status match CA-Clipper 5.3 Intl., Class(y) 2.4b, and Blinker 6. See [case 60](../fall60/README.en.md) for setup.

```sh
python3 referenz/programm.py fall85
python3 referenz/programm.py --dos fall85
```
