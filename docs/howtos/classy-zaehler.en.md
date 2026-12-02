# Build a counter and a subclass with Class(y)

[Deutsch](classy-zaehler.md)

The regular counter adds the requested increment. The fast counter doubles that increment. Both use the same inherited field, and each instance keeps its own count. [Main program](../../beispiele/classy/main.prg) · [Base class](../../beispiele/classy/zaehler.prg) · [Subclass](../../beispiele/classy/schnell.prg)

```sh
python -m plypper compile -w -o classy.ply beispiele/classy/main.prg beispiele/classy/zaehler.prg beispiele/classy/schnell.prg
python -m plypper run classy.ply
```

```text
Normal: 13
Schnell: 26
Normal bleibt: 13
Schnell ist Zaehler: .T.
Ohne Init: U
Per Referenz: 26
```

## Initialize the instance

The class module includes `CLASS(Y).CH`. The `CREATE CLASS Zaehler` declaration generates the class function `Zaehler()`. `Zaehler():New(10)` invokes `Init(10)`, which sets `::nStand` and returns the initialized instance with `RETURN Self`. With `BasicNew()`, `nStand` starts as `NIL`, which `ValType()` reports as `U`.

`EXPORT:` lets other routines access the members that follow. `READONLY` makes `nStand` readable from outside and restricts writes to the permitted class scope. `Schritt()` updates the count on its own object.

## Call the base method

```clipper
METHOD Schritt(nAnzahl)
RETURN ::Super:Schritt(2 * nAnzahl)
```

`Schnellzaehler` inherits from `Zaehler` through `FROM Zaehler`. Its new method doubles the argument and invokes the inherited method on the same object. `oSchnell:Perform("schritt", 3)` selects that message by name. `IsKindOf(Zaehler())` recognizes the inheritance relationship.

`oSchnell:Kopiere(@nKopie)` passes the local variable by reference to the inherited method. Assigning to the parameter also updates the caller's variable. Try creating another fast counter with an initial value of 0. The value 26 remains on the first instance. [Class(y) reference](../referenz/classy.en.md)

## Use class variables to count instances

In the [inventory example](../../beispiele/classy/inventar.prg), each class counts its own instances. `CLASS VAR nAnzahl` belongs to the class object. `CLASS METHOD InitClass` registers the method that sets the initial value when the class is first created. The `Init` instance method increments it through `::Class:nAnzahl`. The base class counts two items and the derived class counts one archive item.

```sh
python -m plypper compile -w -o inventar.ply beispiele/classy/inventar.prg
python -m plypper run inventar.ply
```

```text
Funde: 2
Archiv: 1
Zweiter Fund: Diskette
```

The `cName` field belongs to each instance. Before `RETURN Self`, `Init` stores the object's name and updates the class count. To share one value across subclasses, see `SHARED` and the difference from DOS in the [class reference](../referenz/classy.en.md#class-variables-and-metaclasses).
