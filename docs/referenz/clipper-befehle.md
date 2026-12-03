# CA-Clipper 5.3 command reference

[Deutsch](clipper-befehle.de.md)

These tables show common forms that Plypper handles. See the relevant compatibility profile and linked reference cases for additional clauses and driver-specific limits. The [standard header rules](../../plypper/include/STD.CH) also show forms expanded by the preprocessor. [Function reference](clipper-funktionen.md) · [Compatibility profiles](../clipper-syntax.md)

## Program structure, control flow, and variables

| Command and syntax | Effect |
| --- | --- |
| `ACCEPT [cPrompt] TO Variable` | Reads a line as a string. |
| `ANNOUNCE Symbol` | Declares a module name for the linker. |
| `BEGIN SEQUENCE … [RECOVER [USING Error] …] END SEQUENCE` | Catches a `BREAK` from the block or a called routine. `USING` binds the argument passed to it. |
| `CALL Routine [WITH Arguments]` | Calls a linked target. A historical DOS assembly target needs a Plypper implementation. |
| `CANCEL`, `QUIT` | Exit the program. The caller can read the status set with `ErrorLevel()`. |
| `CLEAR ALL` | Closes work areas and clears runtime state, including the GET list and dynamic variables. |
| `CLEAR MEMORY` | Clears dynamic memory variables. |
| `DECLARE Array[Size]` | Declares a dynamic array. |
| `DO Procedure [WITH Arguments]` | Calls a procedure. `@Name` binds an argument to the caller's variable. |
| `DO CASE … CASE Condition … [OTHERWISE …] ENDCASE` | Executes the first matching case. |
| `DO WHILE Condition … ENDDO` | Tests the condition before each iteration. `LOOP` starts the next iteration and `EXIT` leaves the loop. |
| `EXIT PROCEDURE Name()` | Registers a procedure to run on normal program exit. |
| `EXTERNAL Symbol, …`, `REQUEST Symbol, …` | Declare required linker symbols. `REQUEST DBFCDX` names the CDX driver. |
| `FIELD Name, … [IN Alias]` | Identifies database fields for name resolution. |
| `FOR counter := Start TO End [STEP Step] … NEXT` | Repeats the block across a numeric sequence. The default step is 1. |
| `FUNCTION Name([Parameter, …])` | Begins a function. `RETURN Expression` returns its result. |
| `IF Condition … [ELSEIF Condition …] [ELSE …] ENDIF` | Chooses the first matching branch. |
| `INIT PROCEDURE Name()` | Registers a procedure to run before the normal entry point. |
| `INPUT [cPrompt] TO Variable` | Reads input and evaluates it as a Clipper expression. |
| `LOCAL Name [:= Expression], …` | Declares variables local to the current routine call. |
| `MEMVAR Name, …` | Identifies names as dynamic memory variables. |
| `NOTE Comment` | Begins a comment that extends to the end of the line. |
| `PARAMETERS Name, …` | Binds routine arguments to dynamic parameter variables. |
| `PRIVATE Name [:= Expression], …` | Makes dynamic variables available to the current call and to routines it calls. |
| `PROCEDURE Name([Parameter, …])` | Begins a procedure. |
| `PUBLIC Name [:= Expression], …` | Declares a dynamic variable visible throughout the program. |
| `RELEASE Name, …` | Removes the named dynamic variables. |
| `RESTORE FROM File [ADDITIVE]` | Loads memory variables from a MEM file. `ADDITIVE` preserves existing variables except when the file contains the same names. |
| `RETURN [Expression]` | Exits the routine. Without an expression it returns `NIL`. |
| `RUN Command` | Passes a command to the host shell. |
| `SAVE TO File ALL [LIKE Pattern / EXCEPT Pattern]` | Saves dynamic variables to a MEM file, optionally filtering by name. |
| `SET PROCEDURE TO File [ADDITIVE]` | Names a procedure module. Include any required routines in the Plypper build sources. |
| `STATIC Name [:= Expression], …` | Preserves a variable across calls. At module level it is visible within that source module. Before `FUNCTION` or `PROCEDURE`, `STATIC` makes the routine local to the module. |
| `STORE Expression TO Name, …` | Assigns the same value to one or more targets. |
| `WAIT [cPrompt] [TO Variable]` | Shows a prompt and waits for a key. The optional variable receives the input. |

[Control flow](../../referenz/dos/fall05) · [Memory variables](../../referenz/dos/fall17) · [Error handling](../../referenz/dos/fall36) · [MEM files](../../referenz/dos/fall105)

## Databases and work areas

| Command and syntax | Effect |
| --- | --- |
| `APPEND BLANK` | Adds a blank record to the current table. |
| `APPEND FROM File [FIELDS List] [FOR Condition]` | Imports rows from DBF, SDF, or a supported DELIMITED format. |
| `AVERAGE Expression, … [TO Variable, …]` | Averages the expressions across the selected records. |
| `CLOSE [Alias]`, `CLOSE DATABASES`, `CLOSE INDEXES`, `CLOSE ALL` | Close the named or current work area, all databases, open indexes, or all databases and the active format, respectively. |
| `COMMIT` | Flushes pending changes in open work areas. |
| `CONTINUE` | Resumes a search started with `LOCATE`. |
| `COPY STRUCTURE TO File [FIELDS List]` | Creates an empty DBF with the current table's schema, optionally limited to selected fields. |
| `COPY STRUCTURE EXTENDED TO File` | Writes field definitions as records in a structure table. |
| `COPY TO File [FIELDS List] [FOR Condition]` | Exports records. `SDF` or `DELIMITED` can select text output. |
| `COUNT [TO Variable] [FOR Condition]` | Counts the selected records. |
| `CREATE File [FROM Structure] [VIA Driver] [ALIAS Alias] [NEW]` | Creates and opens a DBF. `FROM` uses an existing structure table. Without it, the table is empty and ready to hold field definitions. Use `DBCREATE()` to create a table directly from an array. |
| `DELETE [Area] [FOR Condition]` | Marks records as deleted. With no scope, it marks the current record. |
| `DISPLAY [Expression, …] [Area]`, `LIST [Expression, …] [Area]` | Show records or the values of the specified expressions. |
| `GO TOP`, `GO BOTTOM`, `GO nRecord`, `GOTO nRecord` | Move the record pointer within the work area. `GO nRecord` uses a physical record number. |
| `JOIN WITH Alias TO File FOR Condition [FIELDS List]` | Writes matching combinations across the two work areas to a new DBF. |
| `LOCATE [FOR Condition] [WHILE Condition]` | Finds the first matching record in the selected scope. `FOUND()` reports the result. |
| `PACK` | Physically removes records marked as deleted. Open the work area in exclusive mode. |
| `RECALL [Area] [FOR Condition]` | Clears deletion marks. |
| `REPLACE Field WITH Expression [, Field WITH Expression] [Area]` | Changes fields in the current work area. Use `ALL` and `FOR` for bulk updates. |
| `SELECT Alias`, `SELECT nArea` | Switches work areas. `SELECT 0` selects a free work area. |
| `SET DELETED ON/OFF` | Controls whether navigation hides deleted records. |
| `SET EXCLUSIVE ON/OFF` | Sets the default mode for subsequent table opens. |
| `SET FILTER TO [Condition]` | Restricts visible records in the current work area. Omit the condition to clear the filter. |
| `SET MEMOBLOCK TO nSize` | Sets the default block size for supported memo formats. |
| `SET OPTIMIZE ON/OFF` | Stores the setting for the program. The historical optimization strategy is open. |
| `SET RELATION TO Expression INTO Alias [ADDITIVE]` | Maintains a key-based relation to the target work area during navigation. `SET RELATION TO` clears relations. |
| `SKIP [nCount] [ALIAS Alias]` | Moves the record pointer by the given count. Defaults to 1. |
| `SORT TO File ON Field, … [FOR Condition]` | Writes a physically sorted copy to a new DBF. |
| `SUM Expression, … [TO Variable, …]` | Totals the expressions across the selected records. |
| `TOTAL ON Expression TO File [FIELDS List]` | Aggregates consecutive records with the same key in the verified grouping profile. |
| `UNLOCK`, `UNLOCK ALL` | Release locks in the current or all work areas. |
| `UPDATE FROM Alias ON Expression REPLACE Field WITH Value` | Updates matching records in the current table based on keys. |
| `USE [File] [ALIAS Name] [NEW] [SHARED/EXCLUSIVE] [READONLY] [VIA Driver] [INDEX List]` | Opens a DBF with the specified settings. Omit the file to close the current work area. |
| `ZAP` | Removes every record from an exclusively opened table. |

Common scope clauses are `ALL`, `REST`, `NEXT n`, `RECORD n`, `FOR`, and `WHILE`. Supported combinations depend on the command. [DBF how-to](../howtos/clipper-dbf.md) · [Transfer clauses and formats](../formate.md#import-and-export-dbf-records) · [SORT and structure files](../../referenz/dos/fall100) · [JOIN, TOTAL, and UPDATE](../../referenz/dos/fall104)

## Indexes and search order

| Command and syntax | Effect |
| --- | --- |
| `DELETE TAG Name [IN File]` | Removes the specified CDX tag. |
| `FIND SearchValue` | Looks up a character value in the active index. Use `SEEK` for expression values. |
| `INDEX ON Expression TO File`, `INDEX ON Expression TAG Name [TO File]` | Creates an NTX index or CDX tag. Verified clauses include `FOR`, `DESCENDING`, `UNIQUE`, and `EVAL … EVERY …`. Further record selection variants for index builds are open. |
| `REINDEX` | Rebuilds the open indexes. |
| `SEEK Expression` | Looks up the key in the active index. `FOUND()` distinguishes a match from a position reached through `SOFTSEEK`. |
| `SET DESCENDING ON/OFF` | Sets the active index's logical order to descending or ascending. |
| `SET INDEX TO [File, …] [ADDITIVE]` | Opens index files. `ADDITIVE` keeps existing indexes open. Omit the list to close them. |
| `SET ORDER TO [nIndex]`, `SET ORDER TO TAG Name [IN File]` | Selects the active index or tag. `SET ORDER TO 0` selects physical record order. |
| `SET SCOPE TO [LowerBound [, UpperBound]]` | Sets or clears key boundaries for the active index. |
| `SET SCOPEBOTTOM TO [Expression]`, `SET SCOPETOP TO [Expression]` | Set or clear one key boundary each. |
| `SET SOFTSEEK ON/OFF` | On a failed lookup, allows positioning at the next suitable key in search order. |
| `SET UNIQUE ON/OFF` | Sets the default treatment of duplicate keys in newly built indexes. |

[NTX and CDX](../formate.md#dbf-indexes-and-memos) · [Scopes and tags](../../referenz/dos/fall103) · [Building indexes](../../referenz/dos/fall113)

## Display, keyboard, and forms

| Command and syntax | Effect |
| --- | --- |
| `? [Expression, …]`, `?? [Expression, …]` | Print expressions with or without a preceding line break, respectively. |
| `@ Row, Column`, `@ Row, Column SAY Expression [PICTURE Mask] [COLOR Color]` | Position the cursor or display formatted text. Rows and columns start at 0. |
| `@ Top, Left, Bottom, Right BOX Frame [COLOR Color]` | Draws a frame with optional fill from the supplied frame character sequence. |
| `@ Top, Left CLEAR TO Bottom, Right` | Clears cells in the region using the current text color and positions the cursor. |
| `@ Row, Column GET Variable [PICTURE Mask] [WHEN Expression] [VALID Expression]` | Registers a field for the next `READ`. `WHEN` controls entry to the field, and `VALID` controls whether it can be left. With `RANGE Lower,Upper` a changed value must fall within the inclusive limits. |
| `@ … GET Variable CHECKBOX …` | Binds a logical value to an interactive checkbox. |
| `@ … GET Variable LISTBOX aItems` | Binds a position or a character value to a visible list. |
| `@ … GET Variable PUSHBUTTON …` | Registers a button for a text form. The verified profile includes keyboard operation and `STATE`. |
| `@ … GET Variable RADIOGROUP …` | Registers a keyboard-operated group. |
| `@ … GET Variable TBROWSE …` | Binds a browse object to the form. The DOS comparison covers keyboard navigation. |
| `@ Row, Column PROMPT Text [MESSAGE Hint]`, `MENU TO Variable` | Collect menu entries and start selection. The variable receives the one-based position or 0 on cancellation. |
| `@ Top, Left TO Bottom, Right [DOUBLE] [COLOR Color]` | Draws a frame with single or double text lines. |
| `CLEAR GETS`, `CLEAR SCREEN`, `CLS`, `CLEAR TYPEAHEAD` | Clear the GET list, screen, or keyboard buffer. `CLEAR` clears both the screen and GET list. |
| `KEYBOARD cKeys` | Queues keys for following input operations. |
| `READ [SAVE]` | Processes the registered GETs. `SAVE` preserves the list for subsequent input. |
| `SAVE SCREEN [TO Variable]`, `RESTORE SCREEN [FROM Variable]` | Save or restore text cells and their attributes using an internal snapshot or a variable. |
| `SET BELL ON/OFF`, `SET INTENSITY ON/OFF`, `SET SCOREBOARD ON/OFF` | Set form or display options. The host renders them through the text profile. |
| `SET COLOR TO [Color, …]`, `SET CURSOR ON/OFF` | Set the text colors or show or hide the cursor. |
| `SET CONFIRM ON/OFF`, `SET ESCAPE ON/OFF` | Control field confirmation and whether Esc cancels `READ`. |
| `SET DELIMITERS ON/OFF`, `SET DELIMITERS TO cCharacter` | Manage the delimiters in the GET display. |
| `SET EVENTMASK TO nMask` | Sets the event mask. Supported input events depend on the host profile. |
| `SET FORMAT TO [File]` | Attaches or detaches a format program for text forms. |
| `SET FUNCTION nKey TO cText` | Binds text input to a function key. |
| `SET KEY nKey TO [Procedure]` | Binds a procedure to a key code or removes the binding. |
| `SET MESSAGE TO [nRow [CENTER]]` | Sets the row for menu messages and optionally centers them. |
| `SET TYPEAHEAD TO [nSize]` | Sets the keyboard buffer size. The default is 50. |
| `SET VIDEOMODE TO 3/18` | Switches between text and the VGA graphics surface in the IDE text panel. |
| `SET WRAP ON/OFF` | Allows navigation to wrap at the end of a menu. |

[Text display](../textbildschirm.md) · [Forms and input](../../referenz/dos/fall03/README.md) · [Additional GET controls](../../referenz/dos/fall93/README.md)

## Files, paths, printing, and reports

| Command and syntax | Effect |
| --- | --- |
| `COPY FILE Source TO Destination` | Copies a file. |
| `DELETE FILE File`, `ERASE File` | Delete the specified file from storage. |
| `DIR [Mask]` | Lists matching files. |
| `EJECT` | Writes a form feed to printer output. |
| `LABEL FORM File [TO PRINTER] [TO FILE Destination]` | Prints labels from a saved template in the verified layout profile. |
| `RENAME Old TO New` | Renames a file. |
| `REPORT FORM File [TO PRINTER] [TO FILE Destination]` | Generates a report from a saved template. Further grouping, page, and layout variants are open. |
| `SET ALTERNATE ON/OFF`, `SET ALTERNATE TO [File [ADDITIVE]]` | Toggle additional text file output and set its destination. |
| `SET CONSOLE ON/OFF` | Toggles ordinary visible console output. |
| `SET DEFAULT TO [Path]`, `SET PATH TO [SearchPaths]` | Set the default directory and search paths for supported file access. |
| `SET DEVICE TO SCREEN/PRINTER` | Selects the destination for positioned output. |
| `SET MARGIN TO [nColumns]` | Sets the margin for printer output. |
| `SET PRINTER ON/OFF`, `SET PRINTER TO [File [ADDITIVE]]` | Toggle printer redirection and set the destination file. |
| `TEXT … ENDTEXT` | Outputs a multiline text block. |
| `TYPE File [TO PRINTER] [TO FILE Destination]` | Displays a text file and optionally redirects the output. |

[Print and text files](../formate.md#print-and-text-files) · [Paths](../../referenz/dos/fall50/README.md) · [Reports and labels](../../referenz/dos/fall112)

## Dates, numbers, and expressions

| Syntax | Effect |
| --- | --- |
| `SET CENTURY ON/OFF` | Controls the year width in formatted dates. |
| `SET DATE [TO] Style`, `SET DATE FORMAT [TO] Mask` | Set the format used by `CTOD()` and `DTOC()`. |
| `SET DECIMALS TO nDecimals`, `SET FIXED ON/OFF` | Control decimal formatting without changing the numeric value. |
| `SET EPOCH TO nYear` | Sets the start of the window for two-digit years. |
| `SET EXACT ON/OFF` | Controls string equality with `=`. `==` always requires an exact match. |
| `:=`, `+=`, `++` | Assign or update a writable variable, field, or array element. |
| `Alias->Field`, `Alias->(Expression)` | Read a field or evaluate an expression in the specified work area. |
| `&Variable`, `&(Expression)` | Evaluates a macro string at runtime. |
| `#include`, `#define`, `#undef` | Include headers and manage preprocessor macros. |
| `#ifdef`, `#ifndef`, `#else`, `#endif` | Control conditional compilation based on defined macros. |
| `#command`, `#xcommand`, `#translate`, `#xtranslate` | Define rewrite rules with expression, list, and optional markers. `#error` and `#stdout` are open. |

[Dates](../../referenz/dos/fall10) · [Numeric formats](../../referenz/dos/fall31) · [Code blocks](../../referenz/dos/fall46/README.md)
