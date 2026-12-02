# Build an account and a bonus subclass with SuperClass

[Deutsch](superclass-konto.md)

The example has an account whose balance is readable from outside, a derived bonus account, and a clone. It uses Plypper's SuperClass runtime functions and runs directly from the public checkout. [Complete source](../../beispiele/superclass/main.prg)

```sh
python -m plypper compile -w -o superclass.ply beispiele/superclass/main.prg
python -m plypper run superclass.ply
```

```text
Konto: 13
Bonus: 24
Schreibversuch: protected
Original: 13
Kopie: 14
```

## Define a class and create instances

1. `Konto()` stores the definition in `STATIC hKlasse`. On the first call, `ChyClassDef("Konto")` opens the definition.
2. `ChyVarType("R")` marks subsequent fields as read-only. `ChyInstName("nStand")` declares the field.
3. `ChyMethod()` registers `Init` and `Buchen` as messages. The first parameter of the block is the object. The block forwards it and the message arguments to the implementation function.
4. `NewClassDef("Konto")` closes the definition. Each call to `NewObject(hKlasse)` creates an object with its own field values. `Konto():Init(10)` sets its opening balance.

## Inherit, call the base method, and clone

`ChyInherit(Konto())` copies the base class members. The bonus class registers `Buchen` again, overriding the inherited message. `SuperBlock("Konto", "Buchen", @bBasis)` retrieves the original method block. `Eval(bBasis, self, nBetrag + 1)` runs it on the current object. Posting 3 to the bonus account with an opening balance of 20 therefore brings it to 24.

`OClone(oKonto)` copies the field values. A subsequent change to the numeric field affects only the clone. Arrays held in fields remain shared by reference.

For an existing project with `#include "SUPERCLS.CH"`, add the header directory from your local SuperClass installation using `-I` or `build.includeDirectories` in the project file. [Header commands and runtime reference](../referenz/superclass.en.md) · [Project file](../formate.en.md#project-file)

## Adapt inherited members and update values by reference

In the [luggage example](../../beispiele/superclass/gepaeck.prg), `Fracht()` inherits the definition from `Gepaeck()`. The cargo class renames the weight field and the category message, and removes the tag. The new `Reserve` method block accesses `self:nFrachtgewicht`. The inherited `Abziehen` method is removed because its block expects the old field name.

```sh
python -m plypper compile -w -o gepaeck.ply beispiele/superclass/gepaeck.prg
python -m plypper run gepaeck.ply
```

```text
Frei: 11
Frei nach Fracht: 4
Frachtart: Transportgut
```

`oFracht:Reserve(@nFrei)` binds the caller's variable to the block parameter `nRest`. The block passes it on to `PlatzAbziehen()` with `@nRest`, so the assignment there updates the same variable. `ChyRenameInst()` and `ChyRenameMeth()` change the member names in the class currently being defined. Update or replace blocks that explicitly use the old names.
