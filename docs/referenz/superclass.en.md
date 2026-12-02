# SuperClass

[Deutsch](superclass.md)

Plypper implements the runtime functions that a SuperClass header expands class declarations into. An existing project can load its local copy of `SUPERCLS.CH` with `-I <directory>` or the project option `build.includeDirectories`. New examples can call the runtime functions directly. [Account example](../howtos/superclass-konto.en.md) · [Project file](../formate.en.md#project-file)

## Commands with SUPERCLS.CH

The table shows the forms in the verified header profile. The rules in the locally installed header determine the spellings it accepts.

| Command or clause | Effect |
| --- | --- |
| `CLASS Name … END CLASS` | Builds the definition and exposes a PRG function that creates new instances. |
| `CLASS Name INHERIT FROM Base`, `INHERIT FROM Base` | Inherits members from a base class. In the verified multiple inheritance profile, the last inherited definition wins a name conflict. |
| `VAR Field` | Declares an instance field with an initial value of `NIL`. |
| `PROTECTED`, `EXPORTED`, `READ ONLY` | Control the visibility of subsequent instance fields. They correspond to `P`, `E`, and `R` in the runtime profile. |
| `METHOD`, `MESSAGE Name METHOD Function` | Associate a message with a PRG method. The registered block receives the object and the message arguments. |
| `MESSAGE Name BLOCK bBlock` | Registers the code block for a message directly. |
| `PUBLIC METHODS`, `PROTECTED METHODS`, `PRIVATE METHODS` | Set the visibility of the following methods. Public calls have been verified. External calls to protected and private methods still need a DOS comparison. |
| `RENAME VAR`, `RENAME MESSAGE` | Rename inherited fields or messages that are kept in the definition. |
| `DELETE VAR`, `DELETE MESSAGE` | Remove inherited fields or messages from the new definition. |
| `::`, `:super(…)`, `:qsuper(…)` | Header forms for sending messages to the current object or calling base methods. The direct runtime equivalents use `SuperBlock()` and `Eval()`. |

## Runtime functions

| Call | Result and effect |
| --- | --- |
| `ChyClassDef(cName)` | Opens and returns a definition. Subsequent declarations apply to that open class. `ChyClassDe()` is also registered. |
| `NewClassDef(cName)` | Closes the open definition of that name and returns it for use with `NewObject()`. Alias `NewClassDe()`. |
| `NewObject(hClass)` | Returns an object with its own fields initialized to `NIL`. An initializer can then be called as an ordinary message. |
| `ChyVarType(cVisibility)` | Sets the mode for subsequent field declarations. `E` is public, `P` is protected, and `R` is readable from outside. Returns `NIL`. |
| `ChyInstName(cField)` | Registers a field in the current mode and returns `NIL`. Alias `ChyInstNam()`. |
| `ChyMessType(cVisibility)` | Sets the mode for subsequent methods. Defaults to `E` for public methods. More access combinations still need DOS verification. Alias `ChyMessTyp()`. |
| `ChyMethod(cMessage, bBlock)` | Registers the block and returns `NIL`. A typical block is `{\|self, arg\| FunctionName(self, arg)}`. Callers can pass arguments by reference. |
| `ChyInherit(oBase)` | Copies the fields and messages from the base object's definition. The inherited members can then be changed or overridden. Returns `NIL`. |
| `SuperBlock(cBase, cMessage [, @bTarget])` | Returns a block from a class that has already been defined and assigns it to the optional output variable. `Eval(bBlock, oInstance, …)` runs it on the specified object. |
| `OClone(oInstance)` | Returns a shallow copy. Subsequent field assignments are independent. Arrays stored in fields retain their references. |
| `ChyRenameInst(cOld, cNew)`, `ChyRenameMeth(cOld, cNew)` | Rename an existing field or method and return `NIL`. Aliases `ChyRenameI()` and `ChyRenameM()`. |
| `ChyDeleteInst(cField)`, `ChyDeleteMeth(cMessage)` | Remove a field or method and return `NIL`. Aliases `ChyDeleteI()` and `ChyDeleteM()`. |

Reading a protected field from outside returns `"protected"` in the verified profile. An external assignment to a protected or read-only field also returns `"protected"` and preserves the old value. Methods may change fields on their own object. If an application reports a missing member, check the inherited names after `RENAME` or `DELETE`. [DOS comparison](../../referenz/dos/fall99/README.en.md) · [Runtime implementation](../../plypper/superclass.py)
