# Plypper DOS reference

[Deutsch](README.de.md)

Use `python referenz/plattform.py` to check the portable reference cases against recorded DOS results. Run individual program tests such as cases 66 and 95 with `python referenz/programm.py fall66 fall95`. Test sources and expected results are in the case directories. A fresh comparison with CA-Clipper uses the local installation described below.

## Reference run

Run this from the repository root.

```sh
python3 referenz/dos/lauf.py
```

The runner creates a new directory in `.lokal/laeufe/` for each invocation and mounts it as writable drive `D:`. It mounts the tool installation read-only on `C:`. It copies the sources with DOS line endings, checks the DOS exit statuses, and compares the result file and compiler diagnostics byte for byte. Compiler and linker logs, the map file, OBJ files, and the DOS EXE remain in the run directory. To use another DOSBox-X installation, pass its executable path with `--emulator`.

## Case 01

`CLIPPER MAIN.PRG /N /W` and `CLIPPER SUPPORT.PRG /N /W` create two OMF objects. `BLINKER @MAIN.LNK` links them with `CT.LIB` and the Clipper runtime into `MAIN.EXE` in DOS MZ format. The symbol map contains `CHARONLY`. The program returns DOS status 7.

| Check | Behavior of the original |
| --- | --- |
| Header and preprocessor | `REFER.CH` defines the `RECORD` command. The expansion calls `WriteResult` in the second module. |
| Dynamic variable scope | `AddToBase(2)` from the second module reads the caller's `PRIVATE nBase` and returns `42`. |
| Code block | The block is created with `nOffset = 4`. After `nOffset := 7`, `Eval(bAdd, 5)` returns `12`. |
| Clipper Tools 3 | `CharOnly("AB", "CABAC")` returns `ABA`. |
| Compiler warning | With `/W`, `MAIN.PRG(6)` produces warning `C1004` for `NBASE`. The compiler assumes a memvar and generates the OBJ file. |
| Error case | The assignment with no right-hand side in `INVALID.PRG(3)` produces `C2002` and DOS status 2. No OBJ file is generated. |

The unchanged DOS files are in [fall01/erwartet](fall01/erwartet). The test program writes `RESULT.TXT` through Clipper's file functions. The database and terminal drivers are linked into the program. Database access, file locking, and screen behavior have their own cases.

## Reference cases from case 05 onward

```sh
python3 referenz/programm.py --dos
```

These runs build `CHECK.PRG` with `CLIPPER CHECK.PRG /N /W` and use the same [Blinker link script](programm.lnk). Each run stores its compiler and linker logs, map, and test result in a separate working directory. To check against recorded original logs without a DOS installation, run `python3 referenz/programm.py`.

- Case 05 checks macro expansion, loops, branches, reference arguments, `STATIC`, numeric expressions, screen cells, and an indexed DBF using xBase commands. In the original, `CHECK.PRG(91)` reports `C1003` for `CODE`. [PRG and header](fall05) · [Original recording](fall05/erwartet)
- Case 06 checks character and word operations, substrings, padding, character ranges, search, tokens, numeric conversions, and bit operations. Edge cases include cascading `CHARREPL`, overlapping searches, empty tokens, and `POSCHAR` with `CSETREF()`. [PRG](fall06/CHECK.PRG) · [Original recording](fall06/erwartet)
- Case 07 opens two DBFs at once, checks the current and alias-qualified work areas, then opens one table read-only under a different alias. The test compares field names, types, widths, decimal places, and record bytes. Reserved DBF header and field descriptor bytes are implementation-specific. [PRG](fall07/CHECK.PRG) · [Original recording and DBF files](fall07/erwartet)
- Case 08 checks deletion marks, recall, and visibility in physical and indexed navigation, including duplicate keys and tables with every record hidden. [Case 08](fall08)
- Case 09 changes keys and data with an NTX open, appends records, and checks `COMMIT` and index order after reopening. [Case 09](fall09)
- Case 10 checks empty dates, the epoch boundary, leap years, date storage, formatting, and the Tools calendar functions. [Case 10](fall10)
- Case 11 writes and reads empty, multiline, and cross-block DBT memos. The original uses 512-byte memo blocks. A single `1A` byte terminates the text. [Case 11](fall11)
- Case 12 checks search modes, wildcards, replacement, edit distance, and sorting by reference. The original linker exports `BEFORATNUM`. [Case 12](fall12)
- Case 13 keeps two NTX files open at once and checks interchange after changes to primary and secondary keys. [Case 13](fall13)
- Case 14 checks a filter that uses a local variable updated later, consecutive matches with `LOCATE` and `CONTINUE`, and filtered `SEEK`. [Case 14](fall14)
- Case 15 checks the runtime macro operator `&` in expressions, function calls, qualified fields, and assignments. [Case 15](fall15)
- Case 16 checks multidimensional arrays, copying overlapping ranges, `SET EXACT` in `ASCAN()`, and array functions with code blocks. [Case 16](fall16)
- Case 17 checks scopes, dynamic parameters, and passing by value and by reference. [Case 17](fall17)
- Case 18 checks binary file operations and the Tools functions `FILESTR()` and `FILESIZE()`. The later `STRFILE()` variant is covered in [case 54](fall54/README.md). [Case 18](fall18)
- Cases 19–22 check conditional GETs, repeated READ, logical and date fields, evaluation order of compound assignments, and GET bindings to DBFs, arrays, and memvars. [Case 19](fall19) · [Case 20](fall20) · [Case 21](fall21) · [Case 22](fall22)
- Case 23 checks NTX files with numeric and date keys. The original uses inverted decimal digit encoding for negatives. The two runtimes read each other's files. [Case 23](fall23)
- Cases 24–26 check Tools mathematics, VGA color bytes, and switching between related work areas. [Case 24](fall24) · [Case 25](fall25) · [Case 26](fall26)
- Cases 27 and 28 check the token environment and file-scoped static variables. [Case 27](fall27) · [Case 28](fall28)
- Case 29 checks physically removing records marked as deleted, rebuilding an index, and resetting the table. `PACK` preserves the DBT and `ZAP` clears it. [Case 29](fall29)
- Case 33 checks three compound NTX keys and updates to their fields. Clipper reads the files built by Plypper and the original files after Plypper updates them. [Case 33](fall33)
- Case 34 checks exclusive and shared DBF work areas, locking, and whether indexed changes are visible after reopening. Separate tests check lock conflicts between Plypper processes and recovery after a process exits abnormally. [Case 34](fall34) · [Multiprocess test](../../tests/test_shared_database.py) · [Recovery](../../tests/test_database_commit.py)
- Case 35 checks character relations, word replacement, width adjustment, bit masks, checksums, and passing by reference. [Case 35](fall35)
- Case 36 checks nested `SEQUENCE` blocks, Clipper's division-by-zero error details, and resuming with a replacement value. [Case 36](fall36)
- Case 37 checks unique NTX keys, navigation relative to skipped records, and interchange in both directions. [Case 37](fall37)
- Case 38 checks character and VGA attribute pairs, color conversion, output, and clearing without moving the cursor. The mode functions of the enhanced DOS driver `CTUS.OBJ` require a separate run. [Case 38](fall38) · [Historical enhanced driver manual](https://harbour.github.io/doc/clct3.html)
- Case 39 checks descending NTX indexes and interchange of updated files in both directions. [Case 39](fall39/README.md)
- Case 40 uses the original Clipper Tools 3.0 US/Canada release to check character classification for all 256 byte values, inversion, starting offsets, and byte ranges. [Case 40](fall40/README.md)
- Case 41 uses the same library to check tab packing and expansion, including fill bytes, quotation marks, and DOS line breaks. [Case 41](fall41/README.md)
- Case 42 checks numeric lookup of English weekday and month names with `NTOCDOW()` and `NTOCMONTH()`. [Case 42](fall42/README.md)
- Case 43 checks the byte sequences of `FTOC()`, `CTOF()`, and `XTOC()`, including signed zero and empty dates. [Case 43](fall43/README.md)
- Case 44 checks name prefixes and dates with full month names using the Clipper 5.3 library from Tools 3.0b. [Case 44](fall44/README.md)
- Case 45 checks both packing formats and short boundary cases for `CHARPACK()` and `CHARUNPACK()` with Tools 3.0b. [Case 45](fall45/README.md)
- Case 46 checks multiline code blocks and evaluation of nested and returned blocks. [Case 46](fall46/README.md)
- Case 47 checks file search, metadata, copying, appending, and moving in one run. [Case 47](fall47/README.md)
- Case 48 checks directories, DOS file names, file metadata, and an open NTX index during a directory change on a FAT12 image. [Case 48](fall48/README.md)
- Case 49 checks error objects for operators and array access and replacement values supplied by the error block. [Case 49](fall49/README.md)
- Case 50 compares the default directory and search paths for DBF, NTX, and file lookups. [Case 50](fall50/README.md)
- Case 51 checks date, display, and database options shared by `SET()` and the corresponding commands. [Case 51](fall51/README.md)
- Case 52 checks DBFNTX error objects, default responses, and a successful retry of a table open. [Case 52](fall52/README.md)
- Case 53 checks file and string checksums, copy timestamps, and copy status functions on a FAT12 image. [Case 53](fall53/README.md)
- Case 54 checks write positions, file creation, overwrite protection, and deletion on FAT12 with Tools 3.0b. [Case 54](fall54/README.md)
- Case 55 compares trigonometry, values on the axes, and the Clipper Tools precision setting. [Case 55](fall55/README.md)
- Case 56 checks separators, saved token and file searches, and reference arguments to `STRSWAP()`. [Case 56](fall56/README.md)
- Case 30 checks database calculations and batch updates with filters and a limited record scope. [Case 30](fall30)
- Cases 31 and 32 check numeric formatting and the corresponding numeric input form with decimal places and signs. [Case 31](fall31) · [Case 32](fall32)
- Case 97 checks `APPEND FROM` and `COPY TO` with DBFNTX, field lists, record scopes, index order, filters, and deletion marks. [Case 97](fall97/README.md)
- Case 98 checks DBF transfer between DBFNTX and DBFCDX, compares error objects, and reads the resulting files in both runtimes. [Case 98](fall98/README.md)
- Case 99 checks the SuperClass core with instances, field visibility, reference arguments, inheritance, and cloned objects. [Case 99](fall99/README.md)
- Cases 100–103 check `SDF` and `DELIMITED`, `COPY STRUCTURE EXTENDED`, `SORT`, printer and screen output, console input, and CDX scopes and tag deletion. [Case 100](fall100) · [Case 101](fall101) · [Case 102](fall102) · [Case 103](fall103)
- Cases 104–112 check `TOTAL`, `JOIN`, `UPDATE`, MEM files, format procedures and `SET` options, four GET controls, record selection, and report and label files. Depending on the case, the runs also compare DBF records, MEM values, screen cells, and text or printer files. [Case 104](fall104) · [Case 105](fall105) · [Case 106](fall106) · [Case 107](fall107) · [Case 108](fall108) · [Case 109](fall109) · [Case 110](fall110) · [Case 111](fall111) · [Case 112](fall112)
- Case 113 compares the record position and field values in progress calls from `INDEX` and `REINDEX` with `EVAL` and `EVERY`. [Case 113](fall113)
- Case 114 checks the error block and exit status after a disallowed call to a protected SuperClass method. [Case 114](fall114)
- Cases 115–119 compare Class(y) aliases, direct method calls and forwarding, scalar values and symbols, four Clipper system classes, an alternate constructor and delegation, and selection of inherited messages. [Case 115](fall115) · [Case 116](fall116) · [Case 117](fall117) · [Case 118](fall118) · [Case 119](fall119)
- Cases 120–124 compare error objects, class-level aliases, qualified instance fields, GET and browse workflows, and object summaries. [Case 120](fall120) · [Case 121](fall121) · [Case 122](fall122) · [Case 123](fall123) · [Case 124](fall124)
- Case 125 checks Flipper graphics modes, drawing, image copies, viewports, and chart data. [Case 125](fall125/README.md)
- Cases 126–129 check PIC files, fonts, drawing and scaling, and graphics menus. [Case 126](fall126/README.md) · [Case 127](fall127/README.md) · [Case 128](fall128/README.md) · [Case 129](fall129/README.md)
- Case 130 checks linear regression and scientific notation. [Case 130](fall130/README.md)
- [Case 131 · CAD layers, objects and native drawings](fall131/README.md)
- [Case 132 · Chart analysis, style and input ranges](fall132/README.md)
- [Case 133 · Printer and plotter graphics](fall133/README.md)
- [Case 134 · Keyboard macros, mouse position and viewport storage](fall134/README.md)
- [Case 135 · Logical adapters and four-color CGA pictures](fall135/README.md)
- [Case 136 · Scroll Lock window movement](fall136/README.md)
- [Case 137 · VGA pages, palettes and fonts](fall137/README.md)
- [Case 138 · BIOS keyboard and input fields](fall138/README.md)
- [Case 139 · Printing, spooling and system switches](fall139/README.md)
- [Case 140 · Conversions, checksums, files and the DOS clock](fall140/README.md)
- [Case 141 · CT.CH, write protection, the displayed clock and timers](fall141/README.md)
- [Case 142 · CT.CH keyboard rules](fall142/README.md)
- [Case 143 · Volume labels and FAT checksums](fall143/README.md)
- [Case 144 · TPC profiles, transfer packets and mail merge](fall144/README.md)
- [Case 145 · TPC table browsers and DBF operations](fall145/README.md)
- [Case 146 · TPC dialogs, keyboard and text display](fall146/README.md)
- [Case 147 · TPC files, directories and file selection](fall147/README.md)
- [Case 148 · OOP input and the Plischka inventory filter](fall148/README.md)
- [Case 149 · OOP paths and type conversions](fall149/README.md)
- [Case 150 · File selection and drives](fall150/README.md)
- [Case 151 · Tables, records and resources](fall151/README.md)
- [Case 152 · Menus, windows and dialogs](fall152/README.md)
- [Case 153 · System, colors and palette](fall153/README.md)
- [Case 154 · OOP.CH and the stock GET editor](fall154/README.md)
- [Case 155 · RCOOP tables, records and NTX indexes](fall155/README.md)
- [Case 156 · RCOOP screen and menu classes](fall156/README.md)
- [Case 157 · RCOOP system tables, users, scripts, registry and help](fall157/README.md)
- [Case 158 · RCOOP exports, headers and configuration](fall158/README.md)
- [Case 159 · RCOOP dialogs, error handling and database transfer](fall159/README.md)
- [Case 160 · REICOM menus and export comparison](fall160/README.md)
- [Case 161 · REICOM dialogs and printer status](fall161/README.md)
- [Case 162 · REICOM configuration and DBF transfer](fall162/README.md)
- [Case 163 · REICOM strings and screen borders](fall163/README.md)
- [Case 164 · Named windows and linker exports](fall164/README.md)
- [Case 165 · Date conversion and monitor palettes](fall165/README.md)
- [Case 166 · Linked DIO modules, GET and DBF](fall166/README.md)
- [Case 167 · WCL directory settings with Escape](fall167/README.md)
- [Case 168 · DIO4CL52 · Named windows](fall168/README.md)
- [Case 169 · DIO4CL52 · Menu levels, cursor and checksum](fall169/README.md)
- [Case 170 · DIO4CL52 · Full source link and indexed DBF](fall170/README.md)
- [Case 171 · DIO4CL52 · Dates, version and palettes](fall171/README.md)
- [Case 172 · DIO4CL52 · WCL 3.1 directory dialog](fall172/README.md)
- [Case 173 · DIO4CL52 · GET insert indicator](fall173/README.md)
- [Case 174 · DIOLIB52 · Named windows and archive exports](fall174/README.md)
- [Case 175 · DIOLIB52 · Menu levels, checksum and saved cursor](fall175/README.md)
- [Case 176 · DIOLIB52 · Full link, calculator and DBF](fall176/README.md)
- [Case 177 · DIOLIB52 · WCL 3.0 directory dialog](fall177/README.md)
- [Case 178 · DIOLIB52 · Insert indicator in the standard GET system](fall178/README.md)
- [Case 179 · DIOCLIP5 · Export inventory and named windows](fall179/README.md)
- [Case 180 · DIOCLIP5 · Menu arrays and saved cursor](fall180/README.md)
- [Case 181 · DIOCLIP5 · Full link and calculator](fall181/README.md)
- [Case 182 · DIOCLIP5 · Clipper GET insert indicator](fall182/README.md)
- [Case 183 · DIOCLIP5 · Original Fax/Telex menu](fall183/README.md)
- [Case 184 · DIOCLIP5 · Fax/Telex confirmation and records](fall184/README.md)
- [Case 185 · DIOCLIP5 · Browse, help and DBF](fall185/README.md)
- [Case 186 · DIOCLIP5 · Print header and file output](fall186/README.md)
- [Case 187 · DIOCLIP5 · Printer selection and complete print job](fall187/README.md)
- [Case 188 · BASECLS · Points and collection objects](fall188/README.md)
- [Case 189 · BASECLS · Container boundaries and callbacks](fall189/README.md)
- [Case 190 · BASECLS · List displays and SuperClass inheritance](fall190/README.md)
- [Case 191 · BASECLS · Color objects and palette fields](fall191/README.md)
- [Case 192 · BASECLS · SET option snapshots](fall192/README.md)
- [Case 193 · BASECLS · Saved screen rectangles](fall193/README.md)
- [Case 194 · BASECLS · Text pages and copied regions](fall194/README.md)
- [Case 195 · BASECLS · Menu bar, menu box and prompt objects](fall195/README.md)
- [Case 196 · BASECLS · MenuTo and PopMenu keyboard selection](fall196/README.md)
- [Case 197 · BASECLS · Mouse functions with the driver](fall197/README.md)
- [Case 198 · BASECLS · Mouse functions without the driver](fall198/README.md)
- [Case 199 · BASECLS · DBF objects and virtual fields](fall199/README.md)
- [Case 200 · BASECLS · Index, scope and dictionary fields](fall200/README.md)
- [Case 201 · BASECLS · Native mouse entry points](fall201/README.md)
- [Case 202 · BASECLS · Internal class maker guard](fall202/README.md)
- [Case 203 · BASECLS · DBF work areas, indexes and relations](fall203/README.md)
- [Case 204 · BASECLS · BarMenu Alt shortcuts](fall204/README.md)
- [Case 205 · BASECLS · Prompt shortcut and menu navigation messages](fall205/README.md)
- [Case 206 · BASECLS · Nested menu boxes](fall206/README.md)
- [Case 207 · BASECLS · Mouse clicks and the event queue](fall207/README.md)
- [Case 208 · BASECLS · Shared DBF in two sessions](fall208/README.md)
- [Case 209 · DBFNDX · Sort and seek](fall209/README.md)
- [Case 210 · DBFNDX · Updates, rebuilding, and memos](fall210/README.md)
- [Case 211 · DBFMDX · Production tags, sort order, and seeks](fall211/README.md)
- [Case 212 · DBFMDX · Updates, tag maintenance, and memos](fall212/README.md)
- [Case 213 · DBFMEMO · Create and read FPT and DBV](fall213/README.md)
- [Case 214 · DBFMEMO · Update memos and an indexed key](fall214/README.md)
- [Case 215 · DBFBLOB · Binary data in indexed memo fields](fall215/README.md)
- [Case 216 · DBFBLOB · Standalone FlexFile store](fall216/README.md)
- [Case 217 · DBXStore · Typed and binary values](fall217/README.md)
- [Case 218 · DBXStore · Updates and directory pages](fall218/README.md)
- [Case 219 · EXTEND · Time, strings, memos and exit keys](fall219/README.md)
- [Case 220 · CLIPPER · Arrays, DBF metadata and record locks](fall220/README.md)
- [Case 221 · EXTEND · Directory arrays and DOS paths](fall221/README.md)
- [Case 222 · CA-Clipper · Memo positions](fall222/README.md)
- [Case 223 · EXTEND · Directories and drives](fall223/README.md)
- [Case 224 · EXTEND · Color pairs and default palettes](fall224/README.md)
- [Case 225 · CLIPPER · Table, field and record information](fall225/README.md)
- [Case 226 · CLIPPER · Relations and target work areas](fall226/README.md)
- [Case 227 · CLIPPER · Order information for NTX and CDX](fall227/README.md)
- [Case 228 · CLIPPER · RDD startup order and filters](fall228/README.md)
- [Case 229 · CLIPPER · Explicit RDD registration](fall229/README.md)
- [Cases 230, 232 and 233 · CLIPPER · Fatal RDD registration errors](fall230/README.md)
- [Case 231 · CLIPPER · Implicit transfer driver registration](fall231/README.md)
- [Case 234 · CLIPPER · Index handles and paths](fall234/README.md)
- [Case 235 · CLIPPER · CDX keys, order and scopes](fall235/README.md)
- [Case 236 · CLIPPER · Custom CDX orders](fall236/README.md)
- [Case 237 · CLIPPER · NDX and MDX order information](fall237/README.md)
- [Case 238 · CLIPPER · CDX order functions](fall238/README.md)
- [Case 239 · CLIPPER · Creating and maintaining CDX orders](fall239/README.md)
- [Case 240 · CLIPPER · Scoped CDX relations](fall240/README.md)
- [Case 241 · CLIPPER · Default drivers and conditional NTX indexes](fall241/README.md)
- [Case 242 · CLIPPER · Partial indexes and the DBF-only driver](fall242/README.md)
- [Case 243 · CLIPPER · Field and memory variable blocks](fall243/README.md)
- [Case 244 · CLIPPER · Symbols and work areas in field blocks](fall244/README.md)
- [Case 245 · CLIPPER · Display contexts and palette functions](fall245/README.md)
- [Case 246 · CLIPPER · Standard output and diagnostics](fall246/README.md)
- [Case 247 · CLIPPER · Screen and printer output](fall247/README.md)
- [Case 248 · CLIPPER · Alert dialog and keyboard selection](fall248/README.md)
- [Case 249 · CLIPPER · Screen-only output and monitor state](fall249/README.md)
- [Case 250 · CLIPPER · Keyboard buffer and NextKey](fall250/README.md)
- [Case 251 · CLIPPER · Polling BIOS keyboard input](fall251/README.md)
- [ObjectDB · DOS reference](objectdb/README.md)

## Original Tools examples

```sh
python3 referenz/originalbeispiel.py
```

The runner uses locally installed original sources and checks their SHA-256 values. It supplies January 1, 1980 to `BIORTHM.PRG`. It records the DOS system date and uses the same value in Plypper. `FILECNT.PRG` counts four prepared files and the directory entries in a separate test directory. The DOS run writes VGA text memory to `VIDEO.BIN` when the program exits. The test compares the first seven rows with Plypper, including colors and blank cells. The original sources stay in the local Tools installation.

`FTOKEN.PRG` is linked as a separate module into a [test program](beispiele/ftoken/CHECK.PRG). The test checks 2,002 tokens, in particular a token spanning the 10,000-byte buffer boundary, and the return value for a missing file. Plypper reports a compatibility value of 64 KiB for `MEMORY(1)`. The example routine itself limits reads to 10,000 bytes.

## Set up local DOS tools

For fresh reference runs, provide the original media and tools separately. The runners expect installed files under `referenz/dos/.lokal/`. Git ignores that directory, including generated logs and DOS output.

### DOSBox-X and CA-Clipper 5.3

1. Install DOSBox-X and pass its location to the runners with `--emulator <path>` or the `DOSBOX_X` environment variable. For portable installations the default paths are `referenz/dos/.lokal/emulator/bin/x64/Release/dosbox-x.exe` on Windows and `referenz/dos/.lokal/emulator/dosbox-x-sdl2/dosbox-x.app/Contents/MacOS/dosbox-x` on macOS. [DOSBox-X releases](https://github.com/joncampbell123/dosbox-x/releases)
2. Install CA-Clipper 5.3 Intl. and Blinker under `referenz/dos/.lokal/c/CLIP53`. The runners expect compiler and linker binaries in `BIN`, libraries in `LIB`, and headers in `INCLUDE`. Deark can also extract the required files locally from `DISK5` and `DISK6`. [Deark](https://entropymine.com/deark/)

```sh
python referenz/dos/entpacken.py --clipper-only --clipper-media "/pfad/zu/Clipper-Medien" --deark "/pfad/zu/deark"
python referenz/programm.py --dos fall39
```

Case 39 uses only the compiler, linker, and libraries shipped with CA-Clipper. Case 01 and the Tools cases also need Clipper Tools 3.

### Clipper Tools 3

Install the Tools under `referenz/dos/.lokal/c/CATOOLS`. If you have a local disk image, the script can prepare it alongside the Clipper media for a DOS run.

```sh
python referenz/dos/entpacken.py --clipper-media "/pfad/zu/Clipper-Medien" --tools-image "/pfad/zu/TOOLS3.IMG" --deark "/pfad/zu/deark"
```

In DOSBox-X, mount the working copy `referenz/dos/.lokal/install/TOOLS3.IMG` as `A:` and run `INSTALL`. Mount `referenz/dos/.lokal/c` as writable `C:`, select `C:\CATOOLS` as the destination, and leave all four installation groups enabled. The runners configure their environment through batch files and mount the installation read-only for reference runs. [Reference profile checksums](SHA256SUMS)

### Tools 3.0b for Clipper 5.3

For the cases that use `CT53.LIB`, apply your locally available Tools 3.0b patch.

```sh
python referenz/dos/patch_tools.py "/pfad/zu/patch30b.zip"
python referenz/programm.py --dos fall44
```

Cases 78, 136 and 137 also use the real-mode driver `CTUS.OBJ` from `53OBJ.LIF`. Copy the driver to `referenz/dos/.lokal/c/CATOOLS/LIB/CTUS.OBJ` or set its path with `CT53_WINDOW_DRIVER`.

### Class(y) and Blinker 6

For the Class(y) cases, the runner expects Class(y) 2.4b in `referenz/dos/.lokal/classy-2.4b` with `INCLUDE/CLASS(Y).CH`, `OBJ/_CYCLASS.OBJ`, and `LIB/CLASSY.LIB`. The default Blinker 6 location is `referenz/dos/.lokal/blinker6` with `Bin/BLINKER.EXE`, `Bin/BLINKER.DLL`, and `Lib/BLXCLP53.LIB`. Set `CLASSY_ROOT` and `BLINKER6_ROOT` to change those paths.

```sh
python referenz/programm.py --dos fall60
python referenz/classy_beispiel.py --archive "/pfad/zu/class24b.zip"
```

The second command uses the unchanged example from your local Class(y) archive. Without `--archive`, the runner looks for `referenz/dos/.lokal/class24b.zip`. [HERITEST reference](fall82/README.md)

The optional reference run for builds and jumping to errors in Multi-Edit also needs the local `MEPROG.ZIP` and `MEMISC.ZIP` archives from Multi-Edit 7.00j in the same directory.

```sh
python referenz/multiedit.py --multiedit "/pfad/zu/multiedit" --classy-archive "/pfad/zu/class24b.zip"
```

The test checks a successful build, navigation to two deliberately faulty lines, and preservation of the last successfully built programs. The [test project file](multiedit/plypper.project.json) points to the temporary directory used for the reference run.
