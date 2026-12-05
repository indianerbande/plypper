# CA-Clipper 5.3 function reference

[Deutsch](clipper-funktionen.de.md)

The signatures show the calls available in Plypper's documented profiles. Database functions use the current work area unless qualified by an alias. Record numbers, array indexes, and character positions usually start at 1. Text coordinates start at 0. [Commands](clipper-befehle.md) · [Clipper Tools](clipper-tools.md)

## Arrays and code blocks

| Call | Result and effect |
| --- | --- |
| `ARRAY(nSize [, nSize, …])` | Creates an array initialized to `NIL`, with multiple dimensions if supplied. |
| `AADD(aArray, xValue)` | Appends and returns the value. |
| `ACLONE(aArray)` | Copies the array, including nested arrays. |
| `ACOPY(aSource, aDestination [, nStart [, nCount [, nDestinationStart]]])` | Copies elements in the specified range and returns the destination array. Nested arrays retain their references. |
| `ADEL(aArray [, nPosition])` | Removes the element, shifts later elements left, and puts `NIL` in the last slot. The array length stays the same. |
| `AINS(aArray [, nPosition])` | Inserts `NIL`, shifts the remaining elements right, and drops the last element. |
| `AFILL(aArray, xValue [, nStart [, nCount]])` | Fills elements and returns the array. |
| `ASIZE(aArray, nLength)` | Shrinks or grows the array. New elements are `NIL`. |
| `ASCAN(aArray, xValueOrBlock [, nStart [, nCount]])` | Returns the first matching position or 0. A supplied block returns `.T.` for a match. |
| `AEVAL(aArray, bAction [, nStart [, nCount]])` | Calls the block with each element and its position. Returns the array. |
| `ASORT(aArray [, nStart [, nCount [, bLess]]])` | Sorts the array in place. The comparison block returns whether its first argument should be ordered before the second. |
| `EVAL(bBlock [, Arguments])` | Evaluates a code block and returns its result. |

[Array reference cases](../../referenz/dos/fall16) · [Code blocks](../../referenz/dos/fall21)

## Strings and picture masks

| Call | Result and effect |
| --- | --- |
| `LEN(cTextOrArray)` | Returns the number of characters or the array length. |
| `ASC(cText)`, `CHR(nByte)` | Read the CP437 byte value of the first character or create the character for a byte. |
| `LEFT(cText, nCount)`, `RIGHT(cText, nCount)` | Return up to the specified number of characters from the left or right edge. |
| `SUBSTR(cText, nStart [, nCount])` | Returns a substring from the given position. With no count, it extends to the end. Negative positions count back from the end. |
| `AT(cSearch, cText)` | Returns the first match position or 0. |
| `STRTRAN(cText, cSearch [, cReplacement [, nFirstMatch [, nCount]]])` | Replaces occurrences, optionally starting at a specified match and limiting the number of replacements. |
| `ALLTRIM(cText)`, `LTRIM(cText)`, `RTRIM(cText)` | Trim spaces from both ends, the left end, or the right end, respectively. |
| `LOWER(cText)`, `UPPER(cText)` | Convert case within the supported character profile. |
| `REPLICATE(cText, nCount)`, `SPACE(nCount)` | Repeat a string or generate a string of spaces, respectively. |
| `TRANSFORM(xValue, cMask)` | Formats a value with a Clipper picture mask. The documented formats also work in `SAY` and `GET`. |
| `EMPTY(xValue)` | Checks for a type-specific empty value, such as empty text, zero, false, or an empty date. |

[String functions](../../referenz/dos/fall06) · [Numeric formats](../../referenz/dos/fall31)

## Numbers, dates, and time

| Call | Result and effect |
| --- | --- |
| `ABS(nValue)`, `INT(nValue)` | Return the absolute value or truncate the fractional part, respectively. |
| `MIN(xLeft, xRight)`, `MAX(xLeft, xRight)` | Return the lesser or greater of two comparable values. |
| `ROUND(nValue, nDecimals)` | Rounds to the specified number of decimal places. |
| `STR(nValue [, nWidth [, nDecimals]])`, `STRZERO(nValue [, nWidth [, nDecimals]])` | Format a number as a string padded with spaces or zeros, respectively. If it overflows the width, the result contains asterisks. |
| `VAL(cText)` | Parses a leading numeric value from a string. |
| `I2BIN(nValue)`, `L2BIN(nValue)` | Encode an integer as two or four little-endian bytes. |
| `BIN2I(cBytes)`, `BIN2L(cBytes)`, `BIN2W(cBytes)` | Decode a signed 16-bit, signed 32-bit, or unsigned 16-bit little-endian integer, respectively. |
| `DATE()`, `TIME()`, `SECONDS()` | Return the host date, the time as `hh:mm:ss`, and the number of seconds since midnight, respectively. |
| `CTOD(cDate)`, `DTOC(dDate)` | Convert between a string and a date using the current date format. |
| `DTOS(dDate)` | Returns a date as a sortable `YYYYMMDD` string. |
| `DAY(dDate)`, `MONTH(dDate)`, `YEAR(dDate)` | Return the day, month, or year as a number. |
| `DOW(dDate)`, `CDOW(dDate)`, `CMONTH(dDate)` | Return the weekday number starting with Sunday at 1, the weekday name, or the month name, respectively. |

## Files and environment

| Call | Result and effect |
| --- | --- |
| `FILE(cFile)` | Checks whether a file can be found on the supported search paths. |
| `DIRECTORY([cMask [, cAttribute]])` | Returns an array containing name, size, date, time, and attributes for each match. [Constants](../../plypper/include/DIRECTRY.CH) |
| `FCREATE(cFile [, nAttribute])`, `FOPEN(cFile [, nMode])` | Return a handle or `-1`. `FCREATE()` truncates an existing file. |
| `FREAD(nHandle, @cBuffer, nBytes)` | Reads into the reference argument and returns the number of bytes actually read. |
| `FREADSTR(nHandle, nBytes)` | Returns characters read from the file. |
| `FWRITE(nHandle, cBytes [, nCount])` | Writes bytes and returns the number actually written. |
| `FSEEK(nHandle, nOffset [, nBase])` | Seeks relative to the file start (0), current position (1), or file end (2). Returns the new position or `-1`. |
| `FCLOSE(nHandle)`, `FERROR()` | Close with a logical result or report the most recent file error code, respectively. |
| `FERASE(cFile)`, `FRENAME(cOld, cNew)` | Delete or rename a file. Return 0 on success and `-1` on error. |
| `MEMOREAD(cFile)` | Reads a text file into a string. |
| `DIRCHANGE(cDirectory)`, `DIRMAKE(cDirectory)`, `DIRREMOVE(cDirectory)` | Change, create, or remove a directory. |
| `DISKCHANGE([cDrive])`, `DISKNAME()` | Change or report the drive in the host profile, respectively. |
| `CURDIR([cDrive])` | Returns the current directory without the drive letter or surrounding backslashes. |
| `DISKSPACE([nDrive])`, `ISDISK(cDrive)` | Report free space in bytes or check whether a drive letter is available. |
| `MAKEDIR(cDirectory)` | Creates a directory and returns 0 or the DOS error code. |
| `GETENV(cName)` | Reads a host environment variable or returns an empty string. |

[File modes](../../plypper/include/FILEIO.CH) · [File operations](../../referenz/dos/fall11) · [Directories and drives](clipper-tools.md#files-and-directories) · [EXTEND.LIB under DOS](../../referenz/dos/fall223/README.md)

## Databases, fields, and locks

| Call | Result and effect |
| --- | --- |
| `DBCREATE(cFile, aStructure [, cDriver])` | Creates a DBF from field descriptions such as `{"PREIS", "N", 8, 2}`. |
| `DBUSEAREA([lNew [, cDriver]], cFile [, cAlias [, lShared [, lReadonly]]])` | Opens a DBF and optionally binds an alias. |
| `DBSELECTAREA(xArea)`, `SELECT([cAlias])`, `ALIAS([nArea])` | Switch work areas, return a work area number, or read its alias, respectively. |
| `DBCLOSEAREA()`, `DBCLOSEALL()` | Close the current work area or all open work areas. |
| `DBAPPEND([lUnlock])`, `DBDELETE()`, `DBRECALL()` | Append an empty record, mark it as deleted, or remove the deletion mark, respectively. |
| `DBCOMMIT()`, `DBCOMMITALL()` | Flush pending changes in the current work area or all work areas. |
| `DBGOTOP()`, `DBGOBOTTOM()`, `DBGOTO(nRecord)`, `DBSKIP([nCount])` | Move to the first record, last record, a physical record number, or a position relative to the current record, respectively. |
| `BOF()`, `EOF()`, `FOUND()`, `DELETED()` | Report the beginning or end boundary, a search match, or a deletion mark as logical values. |
| `RECNO()`, `LASTREC()`, `RECCOUNT()` | Return the current record number or the physical record count. |
| `DBSTRUCT()` | Returns field descriptions containing each field's name, type, width, and number of decimal places. |
| `FCOUNT()`, `DBFIELDINFO(nType, nField)` | Return the field count or a field’s name, type, length or decimal places. |
| `DBINFO(nType)`, `DBRECORDINFO(nType [, nRecord])` | Query table and record information, including buffer state, locks and the position in the active index. [DBFNTX comparison](../../referenz/dos/fall225/README.md) |
| `DBRELATION(nRelation)`, `DBRSELECT(nRelation)` | Return a relation’s expression or target work area number. [DOS comparison](../../referenz/dos/fall226/README.md) |
| `FIELDNAME(nField)`, `FIELDPOS(cName)` | Return a field name or its one-based position, respectively. |
| `FIELDGET(nField)`, `FIELDPUT(nField, xValue)` | Read or write a field in the current record, respectively. |
| `FIELDBLOCK(cField)`, `FIELDWBLOCK(cField, nArea)`, `MEMVARBLOCK(cVariable)` | Return set-get blocks for DBF fields or memory variables. [DOS comparison](../../referenz/dos/fall243/README.md) |
| `DBSETFILTER(bCondition [, cText])`, `DBCLEARFILTER()`, `DBFILTER()` | Set or clear a filter, or return the stored text of its expression. |
| `DBSETRELATION(xDestination, bKey [, cText [, lAdditive]])`, `DBCLEARRELATION()` | Link navigation to a target work area or remove relations. |
| `DBEVAL(bAction [, bFor [, bWhile [, nNext [, nRecord [, lRest]]]]])` | Runs an action for records in the specified scope. |
| `RLOCK()`, `DBRLOCK([nRecord])`, `FLOCK()` | Try to lock the current record, a specified record, or the table, respectively. Check the logical result before writing in shared mode. |
| `DBUNLOCK()`, `DBUNLOCKALL()` | Release locks in the current work area or all work areas. |
| `RDDNAME()`, `RDDSETDEFAULT([cDriver])` | Return the work area's driver or read or set the default driver. |
| `RDDLIST([nType])` | Returns an array of visible registered drivers. [DOS comparison](../../referenz/dos/fall228/README.md) |
| `RDDREGISTER(cName [, nType])` | Registers an available driver and returns `NIL`. [DOS comparison](../../referenz/dos/fall229/README.md) |
| `DBSETDRIVER([cDriver])`, `DBFONLY()` | Read or set the default driver and link the DBF-only driver, respectively. [DOS comparison](../../referenz/dos/fall242/README.md) |
| `DBEDIT([nTop, nLeft, nBottom, nRight, aColumns, cCallback, …])` | Displays the DBF in a text browse. Columns can use expressions, masks, headers, and footers. [Parameters and return values in the test profile](../../referenz/dos/fall91/README.md) |

[DBF how-to](../howtos/clipper-dbf.md) · [DBF formats and locks](../formate.md#dbf-indexes-and-memos) · [DBEVAL scope](../../referenz/dos/fall111)

## Indexes

| Call | Result and effect |
| --- | --- |
| `DBCREATEINDEX(cFile, cExpression [, bKey [, lUnique]])` | Builds an NTX index with the specified key expression. |
| `DBSETINDEX(cFile)`, `DBCLEARINDEX()` | Open an index or close all open indexes. |
| `DBSETORDER(nIndex)`, `INDEXORD()` | Select or report the active index number. |
| `INDEXKEY([nIndex])`, `ORDNAME([nIndex])` | Return the stored key expression or the order name. |
| `DBREINDEX()` | Rebuilds the open indexes. |
| `DBSEEK(xKey [, lSoft [, lLast]])` | Looks up a key in the active index and reports whether it matched. With `lLast`, it looks for the last occurrence of an equal key. |
| `ORDSCOPE(nSide [, xBoundary])` | Reads or sets the key boundary. Use 0 for the top and 1 for the bottom. Pass `NIL` as the second argument to clear it. |
| `DBORDERINFO(nType [, cFile [, xOrder [, xNewSetting]]])` | Reads order information and changes supported settings such as CDX scopes and sort direction. [NTX and CDX comparison](../../referenz/dos/fall227/README.md) · [Extended CDX queries and settings](../../referenz/dos/fall235/README.md) |
| `ORDDESCEND([xTag [, cFile [, lDescending]]])` | Reads the sort direction and can change it on a selected CDX tag. [DOS comparison](../../referenz/dos/fall242/README.md) |
| `ORDDESTROY(cTag [, cFile])` | Removes a CDX tag. |
| `ORDBAGEXT()`, `ORDBAGNAME()`, `ORDFOR()`, `ORDISUNIQUE()`, `ORDSETFOCUS()` | Query the bag and order, or select the controlling order. [DOS comparison](../../referenz/dos/fall238/README.md) |
| `ORDLISTADD()`, `ORDLISTCLEAR()`, `ORDLISTREBUILD()` | Attach, detach or rebuild orders. [DOS comparison](../../referenz/dos/fall239/README.md) |
| `ORDCONDSET()`, `ORDCREATE()` | Specify conditions and a record scope, then create the order. [NTX comparison](../../referenz/dos/fall241/README.md) · [CDX comparison](../../referenz/dos/fall239/README.md) |
| `ORDKEYCOUNT()`, `ORDKEYNO()`, `ORDKEYVAL()`, `ORDKEYGOTO()`, `ORDSKIPUNIQUE()` | Query keys or navigate the order. [DOS comparison](../../referenz/dos/fall238/README.md) |
| `ORDKEYADD()`, `ORDKEYDEL()` | Insert and remove keys in custom CDX orders. [DOS comparison](../../referenz/dos/fall239/README.md) |
| `ORDSETRELATION(xArea, bKey [, cExpression])` | Relate two work areas and set the scope of the child tag. [DOS comparison](../../referenz/dos/fall240/README.md) |

[Indexes and search order](clipper-befehle.md#indexes-and-search-order)

## Display and input

| Call | Result and effect |
| --- | --- |
| `ROW()`, `COL()`, `MAXROW()`, `MAXCOL()` | Return the cursor position or the highest valid row and column numbers. |
| `QOUT([Values])`, `QQOUT([Values])` | Write values with or without a preceding line break, respectively. |
| `OUTSTD([Values])`, `OUTERR([Values])` | Write to standard output or standard error without adding a line break. [DOS comparison](../../referenz/dos/fall246/README.md) |
| `SETPOS(nRow, nColumn)`, `DEVPOS(nRow, nColumn)`, `SETPRC(nRow, nColumn)` | Position the cursor on the text display, current output device, or printer output, respectively. [DOS comparison for DEVPOS](../../referenz/dos/fall247/README.md) |
| `DEVOUT(xValue [, cColor])`, `DEVOUTPICT(xValue, cPicture [, cColor])` | Write a value at the cursor on the active device, with picture formatting for `DEVOUTPICT()`. [DOS comparison](../../referenz/dos/fall247/README.md) |
| `DISPOUT(xValue [, cColor])`, `DISPOUTAT(nRow, nColumn, xValue [, cColor])` | Write directly to the display at the current or specified cursor position. [DOS comparison](../../referenz/dos/fall249/README.md) |
| `ISCOLOR()`, `NOSNOW([lEnabled])` | Report the color mode or read and change the CGA snow suppression flag, respectively. [DOS comparison](../../referenz/dos/fall249/README.md) |
| `PROW()`, `PCOL()` | Return the current printer row and column. The column includes the margin. [DOS comparison](../../referenz/dos/fall247/README.md) |
| `ALERT(cMessage [, aChoices [, cColor]])` | Shows a text dialog and returns the one-based choice, 0 on Esc, or `NIL` for an empty or non-character message. [DOS comparison](../../referenz/dos/fall248/README.md) |
| `SETMODE(nRows, nColumns)`, `GMODE([nMode])` | Set the text grid or read or change the logical video mode in the host profile, respectively. |
| `SETCOLOR([cColor])`, `SETCURSOR([nShape])` | Return the previous color or cursor shape and set the new value if supplied. |
| `COLORSELECT(nIndex)`, `ISDEFCOLOR()`, `SETBLINK([lBlink])` | Select a palette entry, check the startup palette, and switch between blinking and bright backgrounds. [DOS comparison](../../referenz/dos/fall245/README.md) |
| `DISPBEGIN()`, `DISPCOUNT()`, `DISPEND()` | Buffer display updates and track nested display contexts. [DOS comparison](../../referenz/dos/fall245/README.md) |
| `DISPBOX(nTop, nLeft, nBottom, nRight, xFrame [, cColor])` | Draws a frame. `xFrame` can be a built-in frame type or a sequence of frame characters. |
| `SCROLL(nTop, nLeft, nBottom, nRight [, nRows [, nColumns]])` | Scrolls content inside the rectangle or clears it when both offsets are 0. |
| `SAVESCREEN([nTop, nLeft, nBottom, nRight])`, `RESTSCREEN(nTop, nLeft, nBottom, nRight, cScreen)` | Save and restore characters with their VGA attributes. |
| `INKEY()`, `INKEY(0 [, nMask])`, `LASTKEY()` | Read a key code or return the last key code read. `INKEY(0)` waits for input. Positive timeouts are open. |
| `NEXTKEY()` | Reads the pending key code without consuming the key or changing `LASTKEY()`. [DOS comparison](../../referenz/dos/fall250/README.md) · [DOS input](../../referenz/dos/fall251/README.md) |
| `SETKEY(nKey [, bAction])` | Reads or changes a key binding. Passing `NIL` as the second argument clears it. |
| `READINSERT([lEnabled])`, `READKILL([lEnabled])`, `UPDATED()` | Read or modify insert mode and the read-abort flag, or report a change in the most recently processed form. |
| `ACHOICE(nTop, nLeft, nBottom, nRight, aItems [, xSelection [, cFunction, …]])` | Returns the one-based selection in a text list. With no callback, Esc returns 0. [Callback profile](../../referenz/dos/fall88/README.md) |
| `MEMOEDIT(cText [, nTop, nLeft, nBottom, nRight, lEdit, …])` | Opens the text editor. Ctrl+W returns accepted text and Esc returns the original. [Parameters and callback](../../referenz/dos/fall92/README.md) |
| `TBROWSEDB(nTop, nLeft, nBottom, nRight)`, `TBCOLUMNNEW(cTitle, bValue)` | Create a DBF browse and a column definition with a block that supplies its value. |

[Text interface and supported grids](../textbildschirm.md)

## Program state and errors

| Call | Result and effect |
| --- | --- |
| `BREAK([xValue])` | Leaves the current sequence and passes the value to `RECOVER USING`. |
| `ERRORBLOCK([bNew])` | Returns the current error block and installs a new one if provided. |
| `ERRORNEW()` | Creates a Clipper error object. |
| `ERRORLEVEL([nStatus])` | Reads the current process exit status and sets it if an argument is supplied. |
| `IF(lCondition, xThen, xElse)`, `IIF(lCondition, xThen, xElse)` | Return the value of the selected branch. The compiler evaluates only that branch. |
| `MEMORY([nMode])` | Returns a runtime compatibility value for the memory profile. |
| `PCOUNT()` | Returns the number of arguments supplied to the current routine. |
| `SET(nOption [, xValue])` | Reads and changes supported runtime options. The header defines their constants. [SET.CH](../../plypper/include/SET.CH) |
| `SETCANCEL([lEnabled])` | Reads or changes whether the program can be interrupted from the keyboard. |
| `TYPE(cExpression)`, `VALTYPE(xValue)` | Return a type letter for an expression string or an evaluated value, respectively. `NIL` gives `U`. |
| `VERSION()` | Returns the runtime version identifier. |

[Error handling and replacement values](../../referenz/dos/fall49/README.md) · [Runtime registry](../../plypper/runtime.py)
