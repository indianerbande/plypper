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
| `oObject:Class`, `oObject:ClassName`, `oObject:ClassH` | Return the class object, class name, and numeric class handle. Compare handles within the same program run. |
| `oObject:IsKindOf(oClass)` | Returns `.T.` if the instance belongs to or inherits from the given class. |
| `oObject:Perform(Message [, Arg, …])` | Looks up the message dynamically and returns its result. Accepts a name as a string or a symbol object. |
| `::Super:Method(…)` | Looks up the message starting with the first direct base class. The receiver stays the same. |
| `::BaseName:Method(…)` | Selects the named base class as the lookup branch under multiple inheritance. |
| `::Class:Field` | Accesses a class variable from an instance method. |

Under multiple inheritance, the order of the base classes determines method lookup. Naming a base class explicitly makes the choice visible at the call site. [Instance messages](../../referenz/dos/fall60/README.md) · [Class variables](../../referenz/dos/fall61/README.md) · [Multiple inheritance](../../referenz/dos/fall62/README.md) · [Automatic base calls](../../referenz/dos/fall85/README.md)

## Class variables and metaclasses

Plypper stores a `SHARED` variable on the declaring class and shares its value with subclasses. In the recorded DOS comparison, the value remained `NIL` after assignment. `METACLASS Name` adds instance fields and methods from the metaclass to the class object. [SHARED](../../referenz/dos/fall63/README.md) · [METACLASS](../../referenz/dos/fall65/README.md)

## Alias and forward messages

| Syntax | Effect |
| --- | --- |
| `[CLASS] MESSAGE Name METHOD Method` | Maps a message to an implementation with the same or a different name. |
| `[CLASS] MESSAGE Name IS InheritedName`, `MESSAGE Name [IS InheritedName] IN Base` | Adds a name for an inherited message or selects a base class in multiple inheritance. Plypper supplies `CSYMULTI.CH` for sources that include it to use `IN`. |
| `MESSAGE Name IS NULL`, `MESSAGE Name IS DEFERRED` | A null method returns `NIL`. Calling an unimplemented deferred method signals `CLASS(Y)/60`. |
| `[CLASS] VAR Alias IS InheritedField` | Adds a read and write alias for an inherited field. |
| `MESSAGE Name [IS TargetName] TO Field`, `VAR Alias IS TargetField TO Field` | Forwards calls or field access to the object in the target field. `TO SENDER` and `Sender()` address the delegator. |
| `@:Method(…)` | Calls the implementation in the class that defines the current method. |
| `METHOD Name CONSTRUCTOR`, `METHOD Name CTOR` | Adds `ClassName():Name(…)` as an alternate constructor. The result comes from the instance method. |

Plypper accepts the `ACCESS` and `INTERNAL` declaration clauses. The enhanced Class(y) object inspector remains open. [Aliases and direct calls](../../referenz/dos/fall115/README.md) · [Constructor and delegation](../../referenz/dos/fall118/README.md) · [Multiple inheritance](../../referenz/dos/fall119/README.md)

## Scalar values, symbols, and system classes

Arrays, blocks, strings, dates, numbers, logical values, and `NIL` respond to `:Class`, `:ClassName`, and `:ClassH`. Strings and arrays return their length through `:Size()`. Use `:Eval()` to execute a block. `Symbol():New(cName)` and `Symbol():Name` create a symbol object. `oSymbol:Exec(…)` calls the named function and `oSymbol:IsEqual(oOther)` compares names. [DOS comparison](../../referenz/dos/fall116/README.md)

`Error()`, `TBColumn()`, `TBrowse()`, and `Get()` return class objects for `:New(…)` or use as base classes. The DOS comparison covers an `Error` subclass with its own fields, a `TBColumn` heading, a `TBrowse` rectangle, and read and write access to the variable bound to a `Get`. Further system-class messages and edge cases for visibility and qualified field aliases remain open. [DOS comparison](../../referenz/dos/fall117/README.md)
