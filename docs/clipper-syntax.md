# Clipper syntax and compatibility

[Deutsch](clipper-syntax.de.md)

Plypper compiles CA-Clipper 5.3 PRG source and supports selected functions from Clipper Tools 3, Class(y) 2.4b, and SuperClass. The profiles below describe what the linked reference cases exercise. For other variants, consult the historical manuals for [CA-Clipper 5.3](https://harbour.github.io/doc/clc53.html) and [Clipper Tools 3](https://harbour.github.io/doc/clct3.html).

See the [command references and how-tos](README.md) for syntax, arguments, and runnable examples.

## Syntax at a glance

| Area | Supported forms |
| --- | --- |
| Routines and visibility | `PROCEDURE Name(...)`, `FUNCTION Name(...)`, `INIT PROCEDURE`, `EXIT PROCEDURE`, `RETURN [Value]`, `LOCAL`, `STATIC`, `PRIVATE`, `PUBLIC`, `MEMVAR`, `ANNOUNCE`, `REQUEST`, `EXTERNAL` |
| Control flow | `IF ... ELSEIF ... ELSE ... ENDIF`, `DO CASE ... ENDCASE`, `FOR ... NEXT`, `DO WHILE ... ENDDO`, `BEGIN SEQUENCE ... RECOVER USING ... END SEQUENCE` |
| Expressions | `:=`, one-based array indexes, `{\|x\| Expression}` for a code block, `@Variable` for a reference argument, runtime macros with `&` |
| Database | `USE`, `SELECT`, `APPEND BLANK`, `APPEND FROM`, `REPLACE ... WITH`, `INDEX ON ... TO`, `SEEK`, `SET FILTER TO`, `COPY STRUCTURE`, `COPY TO`, `SORT`, `TOTAL`, `JOIN`, `UPDATE` |
| Text interface | `? / ??`, `@ ... SAY`, `@ ... GET`, `READ`, `@ ... BOX`, `@ ... TO`, `@ ... PROMPT`, `MENU TO`, `SAVE SCREEN`, `RESTORE SCREEN` |
| Output and file interchange | `LIST`, `DISPLAY`, `TEXT ... ENDTEXT`, `TYPE`, `SAVE ... ALL LIKE/EXCEPT`, `RESTORE ... ADDITIVE`, `REPORT FORM`, `LABEL FORM` |

The [starter project](../beispiele/einstieg/main.prg) shows a function call across two PRG modules. The [standard header syntax rules](../plypper/include/STD.CH) show supported command forms and optional clauses. More examples cover [control flow and error handling](../referenz/dos/fall36/CHECK.PRG), [code blocks](../referenz/dos/fall46/README.md), [database commands](../referenz/dos/fall95/README.md), and [forms](../referenz/dos/fall93/README.md).

## Known limitations

| Area | Open or different behavior |
| --- | --- |
| CA-Clipper 5.3 | `APPEND FROM` and `COPY TO` support DBF, `SDF`, and `DELIMITED` in the verified variants. Record selection when building indexes, graphics and object clauses for GET controls, `DBRLOCKLIST()`, and the `#error` and `#stdout` directives have gaps. The verified `LISTBOX` is a continuously visible text list with keyboard navigation. |
| Clipper Tools 3 | Missing calls include `WSETMOVE()`, `WSTEP()`, `DSETNOLINE()`, and `SETBELL()`. Direct DOS hardware access and historical network APIs are out of scope. |
| Class(y) 2.4b | Forms such as `MESSAGE ... IS` and inheriting from `Get` are limited. Plypper uses one common value for `SHARED`. The DOS run still returned `NIL` after assignment. [Case 63](../referenz/dos/fall63/README.md) |

`CALL` binds to a target available to Plypper. To call the equivalent of a DOS assembly routine, supply its functionality as a Plypper routine or runtime function. `RUN` uses the host shell. `SET VIDEOMODE` switches IDE output between text mode 3 and the graphics surface for mode 18. That surface renders existing text with the IDE font.

## Supported profiles

Use at most one class profile per module. When a module includes both `SUPERCLS.CH` and `CLASS(Y).CH`, the compiler reports `R2001` at the second active include. This also applies when another header includes either file.

### Class(y) 2.4b

`#include "class(y).ch"` enables the Class(y) dialect. Plypper compiles classes and their methods directly to `.ply` bytecode. List the program PRG first when compiling, followed by the class modules. `plypper run` executes the bytecode. `plypper bundle` builds a standalone EXE. The runtime can still run bytecode from earlier Plypper versions.

The verified profile covers instance and class variables, class methods, `InitClass()`, `New()`, `BasicNew()`, single and multiple inheritance, `Super`, `EXPORT:`, `PROTECTED:`, `HIDDEN:`, reference arguments, `Class`, `ClassName`, `IsKindOf()`, and `Perform()`. `READONLY` and `RO` restrict writes to instance and class variables. Tests cover separate class variable values per subclass, method lookup order, and access through a named base class. A clause such as `, (Arguments)` on a `METHOD` definition calls the base method before the method body. [Base method calls](../referenz/dos/fall85/README.md)

`SHARED` class variables maintain one value for the declaring class and its subclasses. In the DOS test with Class(y), they remained `NIL` after assignment. `METACLASS` supports custom properties and methods on the class object. [SHARED class variables](../referenz/dos/fall63/README.md) · [Metaclasses](../referenz/dos/fall65/README.md)

[Instances and messages](../referenz/dos/fall60/README.md) · [Class variables](../referenz/dos/fall61/README.md) · [Multiple inheritance](../referenz/dos/fall62/README.md) · [READONLY](../referenz/dos/fall84/README.md) · [Class(y) reference](referenz/classy.md) · [Counter how-to](howtos/classy-zaehler.md)

### SuperClass

Sources with `#include "SUPERCLS.CH"` load the existing SuperClass header from an include directory. For the IDE and `compile --project`, set it in `build.includeDirectories`. For direct compiler calls, use `-I /path/to/INCLUDE`. The runtime provides the functions the header uses to build classes and objects. Tests cover independent instances, protected and read-only fields, messages with reference arguments, inheritance, `SuperBlock()`, `OClone()`, and renaming and removing inherited members. An assignment that violates field protection returns `"protected"` and preserves the field value in the verified profile.

The optional DOS comparison uses a local SuperClass installation. Case 114 verifies the program abort after a disallowed call to a protected method. [SuperClass reference](referenz/superclass.md) · [Account how-to](howtos/superclass-konto.md) · [DOS comparison](../referenz/dos/fall99/README.md) · [Method protection](../referenz/dos/fall114/README.md)

### OOP text interface

For projects with a local copy of `OOP.CH`, Plypper supports a text desktop, pop-up menus, and a yes/no dialog on an 80 × 25 grid. The compatibility profile covers keyboard menu navigation, displaying the filter dialog, and returning from the item list to the main menu. `TBrowse` supports numeric DBF columns, `ColorSpec`, `DefColor`, and horizontal scrolling. The comparison uses CP437 characters and VGA color attributes.

Editing forms can update decimal prices directly in DBF fields. OOP enables `SET CONFIRM` at startup. Ctrl+End accepts the active field and ends `READ`. Esc discards input in the active field. After an item is added or after `DELETE` and `PACK`, `TBrowse:RefreshAll()` preserves the selected screen row if there are enough remaining records. File selection, printing, and logging commands are outside this profile.

### CA-Clipper 5.3

The compiler supports an implicit entry point, explicit `PROCEDURE` and `FUNCTION` definitions, module-local routines, and file- or routine-scoped `STATIC` variables. It also supports `LOCAL`, `PUBLIC`, `PRIVATE`, and `MEMVAR`. Routines can declare parameters in the signature or with `PARAMETERS`. Pass arguments by reference with `@Variable`, including in `DO … WITH`. Control flow includes `IF … ELSEIF … ELSE … ENDIF`, `DO CASE`, `DO WHILE`, `FOR … NEXT`, `LOOP`, `EXIT`, and `IIF()`. `BEGIN SEQUENCE`, `BREAK`, and `RECOVER USING` also catch breaks from called routines and code blocks. On division by zero, `ERRORBLOCK()` can pass the error object to `RECOVER` or supply a replacement value.

Expressions support multidimensional arrays with one-based indexing, strings, integers, decimals, dates, logical values, and `NIL`. The runtime implements arithmetic, short-circuit evaluation of `.AND.` and `.OR.`, string comparisons with `SET EXACT`, chained assignments, and operators such as `+=` and `++`. `STR()`, `STRZERO()`, `VAL()`, `ROUND()`, and `SET DECIMALS` support the tested Clipper numeric formats. A code block can evaluate several expressions and use local variables captured when the block was created. The runtime macro operator `&` evaluates expressions and resolves dynamic variable and field names. Array functions such as `ASCAN()`, `AEVAL()`, and `ASORT()` accept code blocks. Use a semicolon at the end of a line to continue a block's parameter list or expressions. [Multiline code blocks](../referenz/dos/fall46/README.md)

The preprocessor handles `#include`, case-sensitive object-like and function-like `#define` macros, `#undef`, `#ifdef`, `#ifndef`, `#else`, `#endif`, `#command`, `#xcommand`, `#translate`, and `#xtranslate` with simple expression and list markers and optional clauses. Plypper loads its own `STD.CH` automatically. The header converts commands such as `APPEND BLANK`, `GO`, `SKIP`, `SELECT`, `?`, and `??` into function calls. The compiler handles `USE` options and multiple field assignments in one `REPLACE`. Use `-I` to add include directories and `-w` to enable warnings. Sources, file output, and text diagnostics use CP437. [Plypper header](../plypper/include/STD.CH) · [CA-Clipper 5.3 preprocessor](https://harbour.github.io/ng/c53g01c/ng12000b.html)

The runtime supports multiple DBF work areas, `FIELD` declarations, `alias->field`, `alias->(Expression)`, and table relations. OEM DBF tables can contain character, logical, decimal, integer, date, and memo fields with DBT companion files. Several ascending or descending NTX indexes on fields or compound character, numeric, and date expressions can be open at once. `INDEX ON … TO … DESCENDING` creates a descending index and can be combined with `UNIQUE`. `SET ORDER` selects the active index. Appending and updating records maintains all open NTX indexes. The documented profiles verify `SEEK`, `SET SOFTSEEK`, `SET FILTER`, `LOCATE`, `CONTINUE`, `DELETE`, `RECALL`, `SET DELETED`, `PACK`, `REINDEX`, and `ZAP`. [Descending NTX indexes](../referenz/dos/fall39/README.md)

`APPEND FROM` adds DBF records to an open table. `COPY TO` exports records from the current table. Both support `FIELDS`, `FOR`, `WHILE`, `NEXT`, `RECORD`, `REST`, `ALL`, and driver selection with `VIA`. [DBF import and export](formate.md#import-and-export-dbf-records)

### DBFCDX

`REQUEST DBFCDX`, `USE … VIA "DBFCDX"`, and `RDDSETDEFAULT()` select the driver for DBF with CDX tags and FPT text memos. The driver loads structural CDX files when opening the table. `INDEX ON … TAG … TO …` and `SET INDEX TO` support separate CDX files. `SET ORDER TO TAG` selects a tag. Indexes can use strings, numbers, dates, logical values, and composite expressions. The reference profile verifies unique, descending, and conditional tags.

Cases 66–69 exchange DBF, CDX, and FPT files with CA-Clipper 5.3. The runtime uses 512-byte CDX pages and compares character keys by their CP437 bytes. [DBFCDX interchange](../referenz/dos/fall66/README.md) · [Key types](../referenz/dos/fall67/README.md) · [Separate CDX files](../referenz/dos/fall68/README.md) · [Conditional tags](../referenz/dos/fall69/README.md)

With `USE … SHARED`, Plypper processes coordinate through the `.<filename>.plypper-locks` directory next to the DBF. `RLOCK()` locks a record, `FLOCK()` locks the table, and `UNLOCK` releases locks. Shared writes require a lock and take changes already saved by other processes into account. To exchange files with Clipper, close them before transferring them. If a process terminates abnormally, Plypper uses the `.<filename>.plypper-journal` next to the DBF to recover the DBF, DBT, and associated NTX files. Recovery tests also cover NTX files in separate directories and an FPT with both a structural and an external CDX.

`DBEVAL()` supports actions and conditions with `FOR`, `WHILE`, `NEXT`, `RECORD`, and `REST`. `COUNT`, `SUM`, `AVERAGE`, and `REPLACE ALL` cover the verified calculations and bulk updates.

Text forms support `CLS`, `@ … SAY`, `GET`, `READ SAVE`, `VALID`, and `WHEN`. GETs bind local variables, dynamic variables, array elements, or DBF fields. The documented form profile supports editing strings, integers, decimals, logical values, and dates. It also covers `SET CONFIRM`, `SET ESCAPE`, `LASTKEY()`, `UPDATED()`, and `SAVESCREEN()`. `SETCOLOR()`, `SET COLOR TO`, and `SAY … COLOR` set VGA attributes, including blinking text in the Tk window. CA Tools calls `WOPEN()`, `WSELECT()`, `WCLOSE()`, and `WACLOSE()` manage overlapping text windows. `WROW()`, `WCOL()`, `WLASTROW()`, `WLASTCOL()`, and `SCREENSIZE()` query window dimensions. `WBOX()` and `WFORMAT()` delimit the writable area. `WSETSHADOW()` sets the shadow color for new windows. `WMOVE()` and `WCENTER()` position windows inside the bounds set by `WBOARD()` and `WMODE()`. `GETINPUT()` and `GETSECRET()` open individual text fields with an optional prompt. `GETSECRET()` displays asterisks. `READINSERT()`, `SET(_SET_INSERT)`, and Insert switch between insert and overwrite modes. [Case 81](../referenz/dos/fall81)

`@ … PROMPT` and `MENU TO` build text menus with arrow-key navigation, initial-letter selection, and optional wrapping through `SET WRAP`. `@ Row, Column` positions the cursor. `WAIT` displays a message and waits for a key. [Case 83](../referenz/dos/fall83/README.md)

`ACHOICE()` displays scrollable lists with enabled and disabled entries. Arrow, Page, and Home/End keys and initial letters change the selection. With no callback, Enter returns the list position and Esc returns `0`. With a callback, the return values from `ACHOICE.CH` control selection, cancellation, continuation, letter search, and redraw. [Case 87](../referenz/dos/fall87/README.md) · [Case 88](../referenz/dos/fall88/README.md)

`DBEDIT()` displays the current DBF in a scrollable window. Without a callback, Enter and Esc leave the record pointer at the last displayed position. A callback receives the mode and current column, and can exit the window, continue, or reload the data with `DE_REFRESH`. `DBEDIT.CH` contains the constants. Default columns and column expressions support picture masks, multiline headers and footers, and horizontal and vertical separators. Set these options for the whole window or per column. [Case 89](../referenz/dos/fall89/README.md) · [Case 90](../referenz/dos/fall90/README.md) · [Case 91](../referenz/dos/fall91/README.md)

`MEMOEDIT()` edits strings and DBF memo fields. Ctrl+W returns the edited text. Esc returns the original. Read-only mode allows scrolling. The program can set the window, starting position, wrap width, and tab size and use a callback to reassign keys. See `MEMOEDIT.CH` for the constants. [Case 92](../referenz/dos/fall92/README.md)

`@ nTop, nLeft, nBottom, nRight GET xSelection LISTBOX aItems` adds a visible text list to a `READ` form. Up, Down, and initial letters move the selection. The list binds a numeric list position or a character value. Entries can be plain text or pairs of display text and selection value. The verified profile supports `WHEN` and `VALID` expressions, a `CAPTION` label, and `COLOR` with seven color specifications. [Case 93](../referenz/dos/fall93/README.md)

`@ … BOX` draws a frame with optional fill and color. `@ … CLEAR TO` clears an area using the current text color. [Case 86](../referenz/dos/fall86/README.md)

`FCREATE()`, `FOPEN()`, `FREAD()`, `FREADSTR()`, `FWRITE()`, `FSEEK()`, `FCLOSE()`, `FERROR()`, `FERASE()`, `FRENAME()`, and `FILE()` cover the verified file operations. `FILEIO.CH` ships with Plypper. `SET DEFAULT` and `SET PATH` control DBF and NTX lookup and `FILE()`. `SET.CH` supplies constants for search paths and the verified date, display, and database options in `SET()`. [File search and default path](../referenz/dos/fall50/README.md)

`TBrowseDB()` and `TBColumnNew()` support object access with `:`, columns that display strings from code blocks, and navigation by row and page. Read keyboard input with `INKEY(0)`. `SETKEY()`, `SAVESETKEY()`, and `RESTSETKEY()` manage the key bindings used by `READ`. `SAVEGETS()` and `RESTGETS()` save and load the dynamic GET list. `SAVECURSOR()` and `RESTCURSOR()` save and restore cursor position and shape. [Input state](../referenz/dos/fall64/README.md)

Argument and range errors in the verified operators, array access, and runtime functions pass a Clipper error object to `ERRORBLOCK()`. The block can return a permitted replacement value or pass the error to `RECOVER` using `BREAK()`. For the verified DBFNTX open errors, the error block can choose a default action or retry. [Error objects](../referenz/dos/fall49/README.md) · [DBFNTX errors](../referenz/dos/fall52/README.md)

### Clipper Tools 3

The [Tools reference](referenz/clipper-tools.md) covers available string, file, math, and screen functions and how drive calls map to the host. Passing by reference with `CSETREF()` is verified for functions including `POSCHAR()`, `CHARSORT()`, `JUSTLEFT()`, `REPLALL()`, `WORDREPL()`, and `CHARRELREP()`. [Parts list how-to](howtos/tools-text.md)

### Flipper 5.0

The Flipper profile supports CGA, EGA and VGA graphics, CAD drawings, charts and regression analysis. The text panel handles mouse and keyboard input. Printer and plotter output can be saved as PostScript and HP-GL files. [Flipper reference](referenz/flipper.md) · [VGA how-to](howtos/flipper-vga.md)
