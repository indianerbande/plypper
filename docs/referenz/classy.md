# Class(y) 2.4b

[Deutsch](classy.de.md)

`#include "CLASS(Y).CH"` enables class syntax in the current PRG module. The header ships with the toolchain. When building directly, list the module that contains the program entry point first. [Counter example](../howtos/classy-zaehler.md)

If the same module also includes `SUPERCLS.CH`, the compiler reports `R2001`. [Class profiles](../clipper-syntax.md#supported-profiles)

## Declare classes and members

| Syntax | Meaning |
| --- | --- |
| `CREATE CLASS Name [FROM Base1, Base2] [METACLASS Meta] [STATIC] [FUNCTION Factory]` | Begins a declaration. `INHERIT` is an alternative to `FROM`. The factory uses the class name by default. `STATIC` makes the factory local to the module. |
| `END CLASS` | Ends the declaration. Write the associated method bodies after this block. |
| `VAR Field1, Field2 [READONLY]` | Declares instance variables initially set to `NIL`. `RO` is an alias for `READONLY`. The clause applies to all fields in the declaration. |
| `CLASS VAR Field [READONLY] [SHARED]` | Declares a class-level value. Unless it is `SHARED`, each subclass has its own value for the inherited variable. |
| `METHOD Name1, Name2` | Declares instance methods. Each method body has the same name as its message. |
| `CLASS METHOD Name1, Name2` | Declares methods whose receiver is the class object. |
| `HIDDEN:` | Restricts the following members to the defining class's scope. This is the declaration's initial visibility. |
| `PROTECTED:` | Makes the following members accessible to the defining class and its subclasses. |
| `EXPORT:`, `VISIBLE:` | Makes the following members public. |
| `METHOD Name([Parameter, …])` | Begins the body of a declared instance or class method. The declaration determines the method type. |
| `METHOD Name(…), (Expression, …)` | Calls the base method of the same name before executing the method body. Use `, BaseMethod(…)` to specify the base method by name. |

Any caller can read a public `READONLY` field. The defining class and its subclasses can write to it. With `PROTECTED: VAR … READONLY`, only the defining class can write. `HIDDEN: VAR … READONLY` prevents writes even from the owner. Write violations reach `ERRORBLOCK()` as `CLASS(Y)` errors. [Visibility and READONLY](../../referenz/dos/fall84/README.md)

## Create objects and send messages

| Call | Result and behavior |
| --- | --- |
| `ClassName()` | Returns the class object. If `InitClass()` is implemented or inherited, it runs when the object is first created. |
| `ClassName():New([Arg, …])` | Creates an instance. If `Init()` exists, the caller receives its return value. Return `Self` from the initializer to have `New()` return the object. |
| `ClassName():BasicNew()` | Creates an instance with fields set to `NIL` and skips `Init()`. |
| `oObject:Field`, `oObject:Field := xValue` | Reads or writes a field as permitted by its visibility. |
| `oObject:Method([Arg, …])` | Sends a message. `@Arg` can bind a caller's variable to the method parameter. |
| `Self`, `::Field`, `::Method(…)` | `Self` refers to the receiver. `::` is shorthand for sending a message to it. |
| `oObject:Class`, `oObject:ClassName` | Return the class object and the class name, respectively. |
| `oObject:IsKindOf(oClass)` | Returns `.T.` if the instance belongs to or inherits from the given class. |
| `oObject:Perform(cMessage [, Arg, …])` | Looks up the message dynamically and returns its result. The name is case-insensitive. |
| `::Super:Method(…)` | Looks up the message starting with the first direct base class. The receiver stays the same. |
| `::BaseName:Method(…)` | Selects the named base class as the lookup branch under multiple inheritance. |
| `::Class:Field` | Accesses a class variable from an instance method. |

Under multiple inheritance, the order of the base classes determines method lookup. Naming a base class explicitly makes the choice visible at the call site. [Instance messages](../../referenz/dos/fall60/README.md) · [Class variables](../../referenz/dos/fall61/README.md) · [Multiple inheritance](../../referenz/dos/fall62/README.md) · [Automatic base calls](../../referenz/dos/fall85/README.md)

## Class variables and metaclasses

Plypper stores a `SHARED` variable on the declaring class and shares its value with subclasses. In the recorded DOS comparison, the value remained `NIL` after assignment. `METACLASS Name` adds instance fields and methods from the metaclass to the class object. [SHARED](../../referenz/dos/fall63/README.md) · [METACLASS](../../referenz/dos/fall65/README.md)

Explicit message aliases and forwarding such as `MESSAGE … IS` or `MESSAGE … TO`, abstract message declarations, `@:`, and scalar classes are still open. Inheritance from Clipper system classes such as `Get` is also open. [Compatibility overview](../clipper-syntax.md#classy-24b)
