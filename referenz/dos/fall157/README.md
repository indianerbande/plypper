# Case 157 · RCOOP system tables, users, scripts, registry and help

[Deutsch](README.de.md)

The test links the installed RCOOP, Clipper, Clipper Tools and SuperClass libraries. Three application functions supply the registry directory (`FindSysTable()`), a color (`SelectColor()`) and a printer (`GetPrinter()`). The program initializes the help filenames and colors in public memory variables. [Test program](CHECK.PRG) · [Link settings](programm.lnk)

| Area | Behavior checked against DOS |
| --- | --- |
| Profiles and scripts | Case-insensitive section and variable lookup, replacing a value and its type, reading the nth match, and reporting a missing match. Script entries survive writing and reloading. A second write creates the backup, an additive read appends, and an invalid command adds a log entry. |
| Users | Duplicate access levels collapse to one entry and survive conversion to an encrypted memo. The test saves a user, rejects an incorrect password, accepts a correct one with different case and surrounding spaces, and reads back the user's signum and levels. The keyboard-driven login checks both the name and hidden password fields. |
| System tables | Creation and field counts for USER, EVENTS, COLORS, EQUATION and PRINTER. The test creates a directory, looks up configured and absent aliases, opens USER and releases it. |
| Help | Creation of the DBF, DBT and the procedure/variable index. The test writes a help entry, splits its references, centers the window, opens the viewer by ID and by context, and submits and cancels the metadata editor. With SCOREBOARD on, READ writes the insert indicator at the top of the screen, outside the restored dialog rectangle. |
| Registry | A new registry creates an indexed root entry. The test appends two children, checks sibling and child counts, navigates to the parent, deletes a branch and reopens the browser. The installed `Registry:FindEntry()` returns false even for an existing key. IDs occupy a 255-byte DBF field. The character index has a 256-byte key. |

The expected data contains 111 output lines and eight complete 80×25 VGA screens. The captures show the help resources, editable references, the active and dismissed help form, the login and password fields, the registry browser and its name editor. The test renames a child, adds one through the popup and deletes it with confirmation. It checks the parameters that Script, Profile, Level, SysTable and User change when passed by reference. Importing the DBX with SDB2Object() returns the value ON and preserves its recorded memo type. [DOS output](erwartet/RESULT.TXT) · [VGA captures](erwartet/WINDOWS.BIN)

The reader traverses the registry index and seeks a child by its dotted ID. Three further records use 86-level paths with identical 256-byte prefixes. The fresh DOS run also opens the DBF, DBT and NTX written by Plypper and compares record order, ID suffixes, and memo contents. [Exchange reader](READ.PRG) · [Reader output](erwartet/lesen/RESULT.TXT)

Run `python3 referenz/programm.py fall157` for the stored comparison. Set `RCOOP_ROOT` to the installation containing the original libraries and headers and run `python3 referenz/programm.py --dos fall157` for a fresh comparison.
