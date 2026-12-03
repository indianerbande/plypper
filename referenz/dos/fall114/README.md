# Case 114 — SuperClass method protection

[Deutsch](README.de.md)

A method in a derived class tries to call a protected method on an instance of the base class. The error block records the original error object's empty subsystem and operation and its zero subcode. The application terminates with status 1 before it reaches `RECOVER` or runs its exit procedure. [SuperClass reference](../../../docs/referenz/superclass.md) · [DOS installation for the comparison](../fall99/README.md)

```sh
python referenz/programm.py fall114
SUPERCLASS_ROOT=/path/to/installation python referenz/programm.py --dos fall114
```
