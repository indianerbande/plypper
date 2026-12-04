# Clipper Tools 3 commands and functions

[Deutsch](clipper-tools.de.md)

Plypper provides Tools functions directly in its runtime. Numeric values, strings, and screen data follow Clipper's CP437 behavior in the verified profiles. Drive and system information reflects the host. [Text formatting how-to](../howtos/tools-text.md)

[Characters](#character-and-byte-operations) · [Search](#search-and-tokens) · [Numbers](#numbers-bits-and-conversion) · [Calendar](#dates-time-and-mathematics) · [Files](#files-and-directories) · [Drives](#system-and-drives) · [Display](#text-display-and-windows) · [Input](#input-and-runtime-options)

## Command forms from CT.CH

| Clipper form | Scope in Plypper |
| --- | --- |
| `USE … INDEX …` | Opens the specified indexes and applies the `CSETRDONLY()` setting for write protection. |
| `SET KEY … TO …`, `SET FUNCTION … TO …` | Record the bound procedure for `CSETKEY()` or the text for `CSETFUNC()`. |
| `SET TYPEAHEAD TO …` | Sets the buffer size and clears the Tools keyboard history. |
| `SAVESETKEY()`, `RESTSETKEY()`, `SETCURSOR()` | Save and restore bindings with their procedure names, or reset the cursor shape. |

[Clipper commands](clipper-befehle.md#display-keyboard-and-forms) · [DOS comparison for input state](../../referenz/dos/fall64/README.md)

## Character and byte operations

In these tables, `nPos` is a one-based character position unless the function says otherwise. Most string functions return the processed string.

| Call | Result and effect |
| --- | --- |
| `ADDASCII(cText, nValue [, nPos])` | Adds to the byte at the given position and keeps the low eight bits. Defaults to the last position. |
| `ASCPOS(cText [, nPos])`, `VALPOS(cText [, nPos])` | Return the CP437 value or decimal digit value at the specified position. |
| `CHARADD(cText, cMask)`, `CHARAND(cText, cMask)`, `CHAROR(cText, cMask)`, `CHARXOR(cText, cMask)` | Apply addition, AND, OR, or XOR to each byte. A shorter mask repeats. |
| `CHARNOT(cText)` | Inverts all bits of each byte. |
| `CHAREVEN(cText)`, `CHARODD(cText)` | Return characters at even or odd positions, respectively. |
| `CHARLIST(cText)`, `CHARNOLIST([cText])` | Return the distinct bytes present in the string or absent from it, respectively. |
| `CHARMIRR(cText [, lKeepSpaces])` | Reverses the text. With `.T.`, trailing spaces remain at the right edge. |
| `CHARMIX(cText [, cOther])` | Interleaves each character with a character from the second string. |
| `CHARONE(cText)`, `CHARONE(cSet, cText)` | Collapse adjacent identical characters. The two-argument form limits the operation to characters from the first string. |
| `CHARONLY(cSet, cText)`, `CHARREM(cSet, cText)` | Keep or remove characters from the given set, respectively. |
| `CHARREPL(cSearch, cText, cReplacement [, lSinglePass])` | Replaces search characters with the corresponding characters in the replacement string. |
| `CHARSORT(cText [, nBlock [, nCompareLength [, nSkip [, nKeyOffset [, nLength [, lDescending]]]]]])` | Sorts fixed-width CP437 blocks. The key offset within each block starts at 0. Text outside the selected range is preserved. |
| `CHARSWAP(cText)` | Reverses the characters in each pair. |
| `WORDONE(cText)`, `WORDONE(cSet, cText)`, `WORDONLY(cSet, cText)` | Work with two-byte words. `WORDONE()` collapses adjacent repeats, and `WORDONLY()` keeps only words from the given set. |
| `WORDSWAP(cText [, lSwapBytes])` | Swaps neighboring two-byte words in pairs. With `.T.`, it also reverses their characters. |
| `WORDTOCHAR(cSearch, cText, cReplacement)`, `WORDREPL(cSearch, cText, cReplacement [, lAnyPosition])` | Replace matching two-byte words with single characters or two-byte words, respectively. |
| `CHARRELA(cFirst, cText, cSecond, cOtherText)` | Returns the first position where both strings match their respective patterns, or 0 if no such position exists. |
| `CHARRELREP(cFirst, cText, cSecond, cOtherText, cReplacement)` | Replaces text in the fourth string at positions where both strings match. |
| `RANGEREM(xFrom, xTo, cText)`, `RANGEREPL(xFrom, xTo, cText, cReplacement)` | Remove or replace characters in the inclusive byte range, respectively. The bounds can be byte values or characters. |
| `PADLEFT(cText, nWidth [, xFill])`, `PADRIGHT(cText, nWidth [, xFill])` | Pad or trim text on the left or right to reach the given width. |
| `CENTER(cText [, nWidth [, xFill [, lBothSides]]])` | Centers text. With `.T.`, pads both ends. |
| `JUSTLEFT(cText [, xFill])`, `JUSTRIGHT(cText [, xFill])` | Move padding to the opposite end while keeping the same length. |
| `REMLEFT(cText [, xFill])`, `REMRIGHT(cText [, xFill])`, `REMALL(cText [, xFill])` | Remove fill characters from the left, right, or both ends. The default fill character is a space. |
| `COUNTLEFT(cText [, xFill])`, `COUNTRIGHT(cText [, xFill])` | Count fill characters at the left or right edge, respectively. |
| `REPLLEFT(cText [, cReplacement [, xFill]])`, `REPLRIGHT(…)`, `REPLALL(…)` | Replace padding on the left, right, or both ends. |
| `EXPAND(cText [, nGap [, xFill]])` | Inserts fill characters between individual characters. |
| `CHARSPREAD(cText, nWidth [, xFill])` | Distributes additional fill characters across existing gaps. |
| `TABEXPAND(cText [, nWidth [, xFill]])`, `TABPACK(cText [, nWidth [, xFill]])` | Expand tabs into fill characters or pack fill characters into tabs. The default grid has eight columns. |
| `POSCHAR(cText, cCharacter [, nPos])`, `POSREPL(cText, cReplacement [, nPos])` | Replace a character or substring. By default the affected portion ends at the right edge. |
| `POSDEL(cText [, nPos [, nCount]])`, `POSINS(cText, cPart [, nPos])` | Delete characters or insert text at the requested position. |
| `POSDIFF(cLeft, cRight [, nSkip])`, `POSEQUAL(cLeft, cRight [, nCount [, nSkip]])` | Find the first difference or the first matching run of the specified length. Return the position or 0. |
| `POSALPHA(cText [, lInvert [, nSkip]])`, `POSLOWER(…)`, `POSUPPER(…)` | Find an ASCII letter of the requested type. With `.T.`, look for a character outside that class. |
| `POSRANGE(xFrom, xTo, cText [, lInvert [, nSkip]])` | Searches for a byte in the range, or outside it when inverted. |
| `CHARPACK(cText [, nMethod])`, `CHARUNPACK(cData)` | Pack or unpack CP437 byte strings in the verified Tools formats. |
| `CSETREF([lSuppressReturn])` | Reads or sets whether to suppress the string return value for supported calls by reference. The reference argument is still updated. |
| `STRSWAP(@cLeft, @cRight)` | Swaps the equal-length prefixes of two variables and returns an empty string. |

Supported reference arguments include the text in `POSCHAR()`, `CHARSORT()`, `JUSTLEFT()`, `JUSTRIGHT()`, and the three `REPL…()` calls. `WORDREPL()` uses its second argument and `CHARRELREP()` uses its fourth. This example restores the previous setting after the update.

```clipper
LOCAL cCode := "A001", lAlt
lAlt := CSetRef(.T.)
PosChar(@cCode, "B", 1)
CSetRef(lAlt)
? cCode
```

[Character operations](../../referenz/dos/fall06) · [Packed byte strings](../../referenz/dos/fall45/README.md) · [Tokens and references](../../referenz/dos/fall56/README.md)

## Search and tokens

| Call | Result and effect |
| --- | --- |
| `ATNUM(cSearch, cText [, nOccurrence [, nSkip]])` | Returns the position of a match or 0. With no occurrence specified, selects the last match. |
| `BEFORATNUM(cSearch, cText [, nOccurrence [, nSkip]])`, `AFTERATNUM(…)` | Return the substring before or after the selected match, respectively. |
| `NUMAT(cSearch, cText [, nSkip])` | Counts matches. |
| `ATADJUST(cSearch, cText, nDestination [, nOccurrence [, nSkip [, xFill]]])` | Moves a match to the target position by inserting or removing padding. |
| `ATREPL(cSearch, cText, cReplacement [, nOccurrence [, lOnlyThis]])` | Replaces up to the specified number of matches. With `lOnlyThis`, replaces only the selected occurrence. |
| `CSETATMUPA([lOverlap])` | Reads or sets whether searches allow overlapping matches. |
| `SETATLIKE([nMode [, cWildcard]])` | Reads or sets the search mode. Mode `1` enables a wildcard for one character. Mode `0` searches literally. |
| `LIKE(cPattern, cText)` | Tests text against a pattern containing `*` and `?`. |
| `STRDIFF(cLeft, cRight [, nReplaceCost [, nDeleteCost [, nInsertCost]]])` | Computes the weighted edit distance between two strings. |
| `TOKEN(cText [, cSeparators [, nToken [, nSkip]]])` | Returns the selected token or an empty string. With no position supplied, returns the last token. |
| `ATTOKEN(cText [, cSeparators [, nToken [, nSkip]]])`, `NUMTOKEN(cText [, cSeparators [, nSkip]])` | Return a token's starting position or count the tokens, respectively. |
| `TOKENLOWER(cText [, cSeparators [, nCount [, nSkip]]])`, `TOKENUPPER(…)` | Change the first letter of each selected token to lowercase or uppercase. |
| `TOKENSEP([lAfter])` | Returns the last delimiter observed by `TOKEN()` before the token, or after it with `.T.`. |
| `TOKENINIT(@cText [, cSeparators [, nSkip]])` | Starts token iteration and normalizes separators in the supplied text. Initializing from a string reference returns `.T.`. |
| `TOKENNEXT([cText])`, `TOKENEND()`, `TOKENAT([lEnd])` | Read the next token, check for the end, or return the token's start or end position, respectively. |
| `SAVETOKEN()`, `RESTTOKEN(cState)` | Save and restore token state within the same runtime. Treat the string returned by `SAVETOKEN()` as opaque. |

[Text search and replacement](../../referenz/dos/fall94/README.md) · [Saving and restoring search state](../../referenz/dos/fall56/README.md)

## Numbers, bits, and conversion

| Call | Result and effect |
| --- | --- |
| `CTON(cNumber [, nBase])`, `NTOC(nNumber [, nBase [, nWidth [, xFill]]])` | Parse or format digits in the specified base from 2 to 36. Defaults to base 10. |
| `NUMAND(nA, nB [, nMore, …])`, `NUMOR(…)`, `NUMXOR(…)`, `NUMNOT(nA)` | Apply bitwise operations to 16-bit values. |
| `NUMLOW(nValue)`, `NUMHIGH(nValue)` | Return the low or high byte, respectively. |
| `NUMROL(nValue, nSteps [, lByte])`, `NUMMIRR(nValue [, lByte])` | Rotate or mirror bits. The byte option changes the operation to byte granularity. |
| `SETBIT(nValue, nPos [, nPos, …])`, `CLEARBIT(nValue, nPos [, nPos, …])`, `ISBIT(nValue, nPos)` | Set, clear, or test bits. Position 1 is the least significant bit. |
| `NUMCOUNT([nChange [, lSet]])` | Returns the internal counter. An argument adds to it, or replaces it when `lSet` is true. |
| `CTOBIT(cSet, cAlphabet)`, `BITTOC(nBits [, cAlphabet [, lAlign]])` | Map characters to bit positions in the given alphabet or convert bits back to characters. |
| `ASCIISUM(cText)`, `CHECKSUM(cText)` | Sum CP437 bytes or compute the Tools checksum. |
| `FTOC(nValue)`, `CTOF(cBytes)` | Encode or read a 64-bit little-endian floating-point number. |
| `HEXTOSTR(cBytes)`, `STRTOHEX(cHex)` | Write two hex digits per CP437 byte or convert hex pairs into bytes. |
| `LTOC(lValue)`, `LTON(lValue)` | Return `"T"`/`"F"` or 1/0, respectively. |
| `XTOC(xValue)` | Encodes values according to their type. Numbers are encoded as bytes and dates as DBF-format text. |
| `BLANK(xValue [, lKeepLength])`, `COMPLEMENT(xValue)` | Produce the type-specific empty value or complement. `COMPLEMENT()` inverts strings one byte at a time. |
| `NUL([Value, …])` | Returns an empty string. |

Set `PLYPPER_CT_LIBRARY=CT53` for programs linked against the patched `CT53.LIB`. In that library `STRTOHEX()` encodes bytes and `HEXTOSTR()` decodes hex pairs. The default uses the original `CT.LIB` names. [DOS comparison](../../referenz/dos/fall140/README.md)

[Numbers and bytes](../../referenz/dos/fall24) · [Binary conversions](../../referenz/dos/fall43/README.md)

## Dates, time, and mathematics

| Call | Result and effect |
| --- | --- |
| `ADDMONTH([dDate [, nMonths]])` | Shifts a date by whole months and clamps the day to the end of the resulting month. |
| `BOM([dDate])`, `EOM([dDate])`, `BOQ([dDate])`, `EOQ([dDate])`, `BOY([dDate])`, `EOY([dDate])` | Return the beginning or end of the month, quarter, or year containing the date. |
| `DOY([dDate])`, `QUARTER([dDate])`, `WEEK([dDate])`, `WOM([dDate])` | Return the day of the year, quarter, calendar week, or week of the month. |
| `ISLEAP([dDate])`, `LASTDAYOM([dDateOrMonth])` | Check for a leap year or return the last day of the month as a number, respectively. |
| `CTODOW(cDay)`, `CTOMONTH(cMonth)`, `NTOCDOW(nDay)`, `NTOCMONTH(nMonth)` | Convert weekday and month names to numbers and back. |
| `DMY([dDate [, lDot]])`, `MDY([dDate])` | Format a date with the full month name and the day or month first, respectively. |
| `TIMEVALID(cTime)`, `TIMETOSEC([cTime])`, `SECTOTIME(nSeconds [, lHundredths])` | Validate or convert values in the Tools time format. |
| `PI()`, `DTOR(nDegrees)`, `RTOD(nRadians)` | Return pi or convert between degrees and radians. |
| `SIN(nAngle)`, `COS(nAngle)`, `TAN(nAngle)`, `COT(nAngle)` | Compute trigonometric values from angles in radians. |
| `ASIN(nValue)`, `ACOS(nValue)`, `ATAN(nValue)`, `ACOT(nValue)`, `ATN2(nY, nX)` | Compute inverse trigonometric functions or the angle from two coordinates. |
| `LOG10(nValue)`, `CEILING(nValue)`, `FLOOR(nValue)`, `SIGN(nValue)` | Compute the base-10 logarithm, the next whole number up or down, or the sign as −1, 0, or 1. |
| `MANTISSA(nValue)`, `EXPONENT(nValue)` | Return components of the binary representation. |
| `CELSIUS(nFahrenheit)`, `FAHRENHEIT(nCelsius)` | Convert temperatures between Fahrenheit and Celsius. |
| `GETPREC()`, `SETPREC([nDecimals])` | Read or set the stored Tools precision from 1 to 16. Output continues to use Clipper's decimal formatting. |
| `FACT(nNumber)` | Computes the factorial in the supported integer range. |
| `FV(nPayment, nInterest, nPeriods)`, `PV(nPayment, nInterest, nPeriods)`, `PAYMENT(nPrincipal, nInterest, nPeriods)` | Compute the future value, present value, or constant payment for the supported annuity model. Pass interest as a rate per period, such as `0.05`. |
| `PERIODS(nPrincipal, nPayment, nInterest)`, `RATE(nPrincipal, nPayment, nPeriods)` | Compute the number of periods or the interest rate per period from the other values. |

[Calendar functions](../../referenz/dos/fall10) · [Trigonometry](../../referenz/dos/fall55/README.md) · [Financial functions](../../referenz/dos/fall70/README.md)

## Files and directories

| Call | Result and effect |
| --- | --- |
| `FILESEEK([cMask [, nAttribute [, lExact]]])` | Starts a search or continues it without a mask. Returns the file name or an empty string. The order follows host file system enumeration and can differ from DOS. |
| `FILENAME()`, `FILEATTR([cMask [, nAttribute]])`, `FILESIZE(…)`, `FILEDATE(…)`, `FILETIME(…)` | Read the current match's name or metadata. Passing a mask to the metadata functions starts a new search. |
| `SAVEFSEEK()`, `RESTFSEEK(cState)` | Save and restore a search context within the same runtime. Continuing a search advances its cursor. |
| `FILESTR(cFile [, nCount [, nOffset [, lStopAtCtrlZ]]])` | Reads a file segment as CP437 text. Each call reads at most 65,520 bytes. |
| `STRFILE(cText, cFile [, lOverwrite [, nOffset [, lTruncate]]])` | Writes a CP437 byte sequence. Its behavior also depends on `CSETSAFETY()`. |
| `FILECOPY(cSource, cDestination [, lKeepOpen])`, `FILECCONT(cDestination)` | Copy a file or resume a copy left open. Return the number of bytes copied in that call. |
| `FILECOPEN()`, `FILECCLOSE()`, `FILECDATI([lTimestamp])` | Check or close an open copy, or read or change whether the file timestamp is preserved. |
| `FILEAPPEND(cSource, cDestination)`, `FILEMOVE(cSource, cDestination)` | Append a file to another file or move it, respectively. |
| `FILEDELETE(cMask [, nAttribute])`, `FILECHECK(cFile)`, `FILEVALID(cFile)` | Delete matching files, check file access, or validate a name under the Tools profile. |
| `TEMPFILE([cDirectory [, cExtension [, nAttribute]]])` | Creates a temporary file and returns its name. |
| `TRUENAME(cFile)` | Returns a resolved host path in the supported DOS path profile. |
| `CSETSAFETY([lEnabled])`, `SETFCREATE([nAttribute])` | Read or change Tools options for overwriting and file creation. |
| `SETFATTR(cFile, nAttribute)`, `SETFDATI(cFile [, dDate [, cTime]])` | Change supported file attributes or a file timestamp. |
| `DIRCHANGE(cDirectory)`, `DIRMAKE(cDirectory)`, `DIRREMOVE(cDirectory)`, `DIRNAME([cDrive])` | Change, create, or remove a directory, or report the current directory for a drive. |

[Files and metadata](../../referenz/dos/fall48/README.md) · [Search and result order](../../referenz/dos/fall56/README.md)

## Database information

| Call | Result and effect |
| --- | --- |
| `DATATYPE(xValue)`, `DATATYPE(@Variable)` | Returns a numeric type code. For a reference, it also sets the bit with value 32. |
| `DBFSIZE()`, `DBFDSKSIZE()` | Return size information for the current DBF under the Tools profile. |
| `FIELDNUM(cName)` | Returns the one-based field position. |
| `FIELDTYPE(nField)`, `FIELDSIZE(nField)`, `FIELDDECI(nField)` | Return a field's type, width, or number of decimals. |

[DBF functions](clipper-funktionen.md#databases-fields-and-locks)

## System and drives

| Call | Result and effect |
| --- | --- |
| `DISKNAME()`, `DISKCHANGE([cDrive])` | Report the drive name or attempt to change the drive under the host profile. |
| `DISKFREE([cDrive])`, `DISKTOTAL([cDrive])` | Return free or total space in bytes. |
| `DISKREADY([cDrive [, lDOS]])`, `DISKREADYW(…)`, `DISKSTAT()` | Check whether a drive is ready or writable, or report the result of the last check. |
| `DRIVETYPE([cDrive])`, `DISKTYPE(…)`, `FLOPPYTYPE(…)`, `NETDISK(…)` | Query the drive properties exposed by the host. |
| `NUMDISKL()`, `NUMDISKF()`, `NUMDISKH()` | Report counts of detected logical, floppy, or hard disk drives. |
| `VOLSERIAL([cDrive])` | Queries the volume serial number if the host profile makes it available. |
| `NUMFILES()`, `FILESMAX()`, `FILESFREE()` | Report emulated file handle limits or the number of available handles. |
| `GETCOUNTRY()`, `OSVER()`, `ENVPARAM()`, `GETENV(cName)` | Return the country code, host operating system, or environment information. |
| `DOSPARAM()`, `EXENAME()` | Return the arguments as a single string or the program path, respectively. |
| `MILLISEC(nDelay)`, `WAITPERIOD([nHundredths])` | Wait for a number of milliseconds, or set a deadline and report whether it is still pending. |
| `RAND([nSeed])`, `RANDOM([lSigned])` | Generate a pseudorandom value or a random word under the Tools profile. |
| `SSETBREAK([lEnabled])`, `SSETVERIFY([lEnabled])` | Read and set the emulated compatibility options. |
| `TOOLVER([lCheck])` | Returns the Tools profile identifier. |

NetWare, NetBIOS, IPX/SPX, DOS serial functions, and direct access to hardware ports or raw disks are outside this profile. `NNETWORK()`, `NNETWHOAMI()`, `NNETSTAID()`, and `NNETSTANUM()` return compatibility values for a local offline session. [Host drive profiles](../../referenz/dos/fall80/README.md)

## Text display and windows

Screen and window coordinates start at 0. A window can have a writable interior and a shadow.

| Call | Result and effect |
| --- | --- |
| `WOPEN(nTop, nLeft, nBottom, nRight [, lClear])` | Opens a text window and returns its number. |
| `WSELECT([nWindow])`, `WCLOSE()`, `WACLOSE()`, `WNUM()` | Read or select the active window, close the current window or all windows, or report the highest open window number, respectively. Window 0 is the base screen. |
| `WROW([lVisible])`, `WCOL(…)`, `WLASTROW(…)`, `WLASTCOL(…)` | Return the top, left, bottom, and right window boundaries. |
| `WFROW([lRelative])`, `WFCOL(…)`, `WFLASTROW(…)`, `WFLASTCOL(…)` | Return the boundaries of the writable interior or its margin widths. |
| `WBOX([xFrame])`, `WFORMAT([nTop, nLeft, nBottom, nRight])` | Draw a frame or adjust the window's inner margins, respectively. |
| `WBOARD([nTop, nLeft, nBottom, nRight])`, `WMODE([lTop, lLeft, lBottom, lRight])` | Set the window board and control which edges windows may extend beyond. |
| `WMOVE(nTop, nLeft)`, `WCENTER([lCenter])` | Move the active window or position it within the window bounds. |
| `WSETMOVE([lEnabled])`, `WSTEP(nRows,nColumns)`, `KSETSCROLL([lOn])` | Control interactive movement with Scroll Lock and the arrow keys. Escape returns to the starting position. |
| `WSETSHADOW([nAttribute])`, `SETBOXGROW([nDelay])`, `GETBOXGROW()` | Set the shadow for new windows or manage the timing for frame effects. |
| `MAXROW()`, `MAXCOL()`, `NUMCOL()`, `SCREENSIZE([lPhysical])` | Return the highest valid row and column, the column count, or the text memory size in bytes, respectively. Each cell takes two bytes. |
| `GETSCRMODE()`, `SETSCRMODE(nMode)` | Read or set the DOS text mode in the supported grid profile. |
| `GETCLEARA()`, `GETCLEARB()`, `SETCLEARA([xAttribute])`, `SETCLEARB([xCharacter])` | Read or set the attribute and character used to clear cells. |
| `CLEAREOL([nRow [, nColumn]])`, `CLEARWIN([nTop, nLeft, nBottom, nRight, xAttribute, xCharacter])` | Clear the rest of a line or an entire region. |
| `CHARWIN(nTop, nLeft, nBottom, nRight, xNew [, xOld])`, `COLORWIN(nTop, nLeft, nBottom, nRight, xNew [, xOld])` | Replace characters or attributes in a region. |
| `CLEARSLOW([nDelay, nTop, nLeft, nBottom, nRight, xCharacter])` | Clears the region in stages. |
| `COLORTON(xColor)`, `NTOCOLOR([nAttribute [, lSymbolic]])` | Convert between a color specification and a VGA attribute. |
| `COLORREPL(xNew [, xOld])`, `INVERTWIN([nTop, nLeft, nBottom, nRight])`, `INVERTATTR([xAttribute])` | Replace attributes or swap their color components. |
| `SCREENATTR([nRow [, nColumn]])`, `SCREENSTR([nRow [, nColumn [, nCount]]])` | Read an attribute or characters from the visible text display. |
| `STRSCREEN(cCells [, nRow [, nColumn]])`, `SCREENMIX(cText, cAttribute [, nRow [, nColumn]])` | Write character and attribute pairs or text with separate attributes. |
| `SAYSCREEN(cText [, nRow [, nColumn]])` | Writes text at the given position and preserves the destination attributes. |
| `SCREENMARK(cText [, xAttribute [, lCase [, lAll [, cBefore [, cAfter]]]]])` | Finds and highlights text on the screen. |
| `SCREENFILE(cFile [, lOverwrite [, nOffset [, lTruncate]]])`, `FILESCREEN(cFile [, nOffset])` | Save or load text cells as character and attribute bytes. |
| `SAYDOWN(cText [, nDelay, nRow, nColumn])`, `SAYSPREAD(…)`, `SAYMOVEIN(…)` | Draw text vertically, spread it out from the center, or slide it into place. |
| `SHOWTIME([nRow, nColumn, lShort, xColor, lTwelveHour])` | Controls the clock display in the text profile. |

[Text output and attributes](../../referenz/dos/fall57/README.md) · [Windows and keyboard](../../referenz/dos/fall81) · [Host display](../textbildschirm.md)

## Input and runtime options

| Call | Result and effect |
| --- | --- |
| `COUNTGETS()`, `CURRENTGET()` | Report the GET count or the active GET's position. |
| `GETFLDROW([nGET])`, `GETFLDCOL([nGET])`, `GETFLDVAR([nGET])` | Report the row, column, or variable name of a GET. |
| `GETINPUT(cStart [, nRow [, nColumn [, lShow [, cPrompt]]]])`, `GETSECRET(…)` | Open a single input field. `GETSECRET()` masks input with asterisks. |
| `CSETCURS([lVisible])`, `SETCURSOR([nShape])` | Read or set the text cursor's visibility or shape. |
| `KEYSEND(cKeys)`, `DSETTYPE()`, `SETLASTKEY(nKey)`, `NUMFKEY()` | Queue input, read the buffer size, set the last key code, or report the emulated number of function keys, respectively. |
| `KEYREAD()`, `CSETKEY()` | Return the packed keyboard history and the bound procedure name recorded by the Tools header. |
| `SAVEGETS()`, `RESTGETS(xState)` | Save and load the dynamic GET list. |
| `SAVECURSOR()`, `RESTCURSOR(xState)` | Save and restore cursor position and shape. |
| `SAVESETKEY()`, `RESTSETKEY(xState)` | Save and restore the key bindings used by `READ`. |
| `CSETDATE()`, `CSETDECI()`, `CSETDEFA()`, `CSETPATH()` | Read the date format code, decimal places, default directory, or search path, respectively. |
| `CSETALL([cState])` | Reads the Tools runtime profile and can restore supported settings from a previously saved state. |
| `CSETCENT([lEnabled])`, `CSETCONF(…)`, `CSETDELE(…)`, `CSETESCA(…)`, `CSETEXAC(…)`, `CSETEXCL(…)`, `CSETSOFT(…)`, `CSETUNIQ(…)` | Read or set options for century display, confirmation, deletion marks, Esc, string comparison, exclusive table access, soft seek, and unique indexes. |

[Saved input state](../../referenz/dos/fall64/README.md) · [Clipper form reference](clipper-befehle.md#display-keyboard-and-forms)

## DOS comparisons for the portable Tools 3 profile

The historical catalog has 813 entries. Plypper registers 461 function names that appear in DOS comparison programs. Another 351 entries involve devices or services outside the portable profile. One entry groups the CSET switches. The comparisons cover the arguments, devices and outputs described in each case.

`COM_CRC()` calculates checksums over bytes with a starting value and an optional polynomial. `SETDATE()` and `SETTIME()` set the running VM’s clock. `FILESEEK()` follows the host directory entry order. Case 56 compares the ordering on FAT.

The XT processor-speed benchmark `SPEED()` and segmented DOS memory reads with `PEEKSTR()` are outside the portable profile. The manual's `CSETxxxx` entry describes the individual named CSET switches.

Direct printer output uses the host printer profile. The comparison for `GETSHARE()` and `SETSHARE()` covers the numeric setting. Sharing enforcement between DOS processes on a network drive remains unverified. The BIOS input and header binding cases also use `CTKBD.CH` and `CTSCAN.CH`.

- [Scroll Lock window movement · 136](../../referenz/dos/fall136/README.md)
- [VGA pages, palettes and fonts · 137](../../referenz/dos/fall137/README.md)
- [BIOS keyboard and input fields · 138](../../referenz/dos/fall138/README.md)
- [Printing, spooling and system switches · 139](../../referenz/dos/fall139/README.md)
- [Conversions, checksums, files and the DOS clock · 140](../../referenz/dos/fall140/README.md)
- [CT.CH, write protection, the displayed clock and timers · 141](../../referenz/dos/fall141/README.md)
- [CT.CH keyboard rules · 142](../../referenz/dos/fall142/README.md)
- [Volume labels and FAT checksums · 143](../../referenz/dos/fall143/README.md)
