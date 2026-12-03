# SuperClass

[Deutsch](superclass.de.md)

Plypper implements the runtime functions that a SuperClass header expands class declarations into. An existing project can load its local copy of `SUPERCLS.CH` with `-I <directory>` or the project option `build.includeDirectories`. New examples can call the runtime functions directly. [Account example](../howtos/superclass-konto.md) · [Project file](../formate.md#project-file)

## Commands with SUPERCLS.CH

Use the SuperClass profile for a module that includes `SUPERCLS.CH`. If it also includes `CLASS(Y).CH`, the compiler reports `R2001`. [Class profiles](../clipper-syntax.md#supported-profiles)

The table shows the forms in the verified header profile. The rules in the locally installed header determine the spellings it accepts.

| Command or clause | Effect |
| --- | --- |
| `CLASS Name … END CLASS` | Builds the definition and exposes a PRG function that creates new instances. |
| `CLASS Name INHERIT FROM Base`, `INHERIT FROM Base` | Inherits members from a base class. In the verified multiple inheritance profile, the last inherited definition wins a name conflict. |
| `VAR Field` | Declares an instance field with an initial value of `NIL`. |
| `PROTECTED`, `EXPORTED`, `READ ONLY` | Control the visibility of subsequent instance fields. They correspond to `P`, `E`, and `R` in the runtime profile. |
| `METHOD`, `MESSAGE Name METHOD Function` | Associate a message with a PRG method. The registered block receives the object and the message arguments. |
| `MESSAGE Name BLOCK bBlock` | Registers the code block for a message directly. |
| `PUBLIC METHODS`, `PROTECTED METHODS`, `PRIVATE METHODS` | Set the visibility of subsequent methods. Methods of the same concrete class can call protected and private methods. |
| `RENAME VAR`, `RENAME MESSAGE` | Rename inherited fields or messages that are kept in the definition. |
| `DELETE VAR`, `DELETE MESSAGE` | Remove inherited fields or messages from the new definition. |
| `::`, `:super(…)`, `:qsuper(…)` | Header forms for sending messages to the current object or calling base methods. The direct runtime equivalents use `SuperBlock()` and `Eval()`. |

## Runtime functions

| Call | Result and effect |
| --- | --- |
| `ChyClassDef(cName)` | Opens a definition and returns `NIL`. Subsequent declarations apply to that open class. Alias `ChyClassDe()`. |
| `NewClassDef(cName)` | Closes the open definition and returns its numeric class handle for `NewObject()`. Alias `NewClassDe()`. |
| `NewObject(hClass)` | Returns an object with its own fields initialized to `NIL`. An initializer can then be called as an ordinary message. |
| `oObject:ClassH()`, `oObject:ClassName()` | Return the numeric class handle and the uppercase class name. |
| `ChyVarType(cVisibility)` | Sets the mode for subsequent field declarations. `E` is public, `P` is protected, and `R` is readable from outside. Returns `NIL`. |
| `ChyInstName(cField)` | Registers a field in the current mode and returns `NIL`. Alias `ChyInstNam()`. |
| `ChyMessType(cVisibility)` | Sets the mode for subsequent methods. `E` is public and the default. `P` and `R` select protected and private methods. Alias `ChyMessTyp()`. |
| `ChyMethod(cMessage, bBlock)` | Registers the block and returns `NIL`. A typical block is `{\|self, arg\| FunctionName(self, arg)}`. Callers can pass arguments by reference. |
| `ChyInherit(oBase)` | Copies the fields and messages from the base object's definition. The inherited members can then be changed or overridden. Returns `NIL`. |
| `SuperBlock(cBase, cMessage [, @bTarget])` | Returns a block from a class that has already been defined and assigns it to the optional output variable. `Eval(bBlock, oInstance, …)` runs it on the specified object. If the class or message is missing, the output variable retains its value and the call returns the third argument or `NIL`. |
| `OClone(oInstance)` | Returns a shallow copy. Subsequent field assignments are independent. Arrays stored in fields retain their references. |
| `ChyRenameInst(cOld, cNew)`, `ChyRenameMeth(cOld, cNew)` | Rename an existing field or method and return `NIL`. Aliases `ChyRenameI()` and `ChyRenameM()`. |
| `ChyDeleteInst(cField)`, `ChyDeleteMeth(cMessage)` | Remove a field or method and return `NIL`. Aliases `ChyDeleteI()` and `ChyDeleteM()`. |

A method can access protected and read-only fields on another instance of the same concrete class. Reading a protected field from outside the class returns `"protected"`. Assigning a protected or read-only field from outside the class returns `"protected"` and preserves the old value. [DOS comparison](../../referenz/dos/fall99/README.md)

A disallowed call to a protected or private method invokes the error block and exits with status 1. This also applies between instances of a base and a derived class. `SuperBlock()` can retrieve a protected or private method's block for an explicit `Eval()` call. [DOS abort test](../../referenz/dos/fall114/README.md)

`ChyDone` is an internal DOS entry point of `NewClassDef()`. A direct `ChyDone()` call reports `BASE/1133` for `array assign` in the verified profile. [DOS comparison](../../referenz/dos/fall99/README.md)
