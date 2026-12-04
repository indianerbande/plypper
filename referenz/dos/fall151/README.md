# Case 151 · OOP.LIB databases, resources and array browsing

[Deutsch](README.de.md)

The test creates its own DBF and memo files. It compares 152 output lines, compiler diagnostics and the exit status against CA-Clipper and the installed OOP.LIB. [Test program](CHECK.PRG) · [DOS output in CP437](erwartet/RESULT.TXT)

| API | Behavior exercised |
| --- | --- |
| `DataBase()` | Initialization and defaults written by reference, a missing file, opening and activating an alias, restoring the work area, index calls and closing. The tested `:OpenIndex()` call leaves the index list empty. `:SetOrder(2)` leaves the recorded order at 0 and `:ReIndex()` sets it to 1. `:Close()` closes the DBF while the object still reports `:IsOpen == .T.`. |
| `Record()` | `:NewRecord()` initializes three arrays. `:GetRecord()` collects field names and values and keeps a separate snapshot in `:Origin`. Repeating the read appends the fields again. `:SaveRecord(n)` writes back to record n and `:SaveRecord()` appends a record. The test also reads directly from a freshly allocated object. |
| `TBArray()`, `ColorType()`, `SkipFunction()`, `AMax()`, `ATrim()`, `TBControl()` | Copying the source, marks, screen attributes, coordinates and formatting of character, numeric, date and logical cells. Keystrokes exercise scrolling, paging, Home and End. The test sends all 16 supported navigation keys to `TBControl()`. `SkipFunction()` returns the number of positions moved and updates the caller’s position by reference. |
| `Resource()`, `ResourceFile()` | Resource names, IDs, types and data, deriving the default filename from the program name, opening with and without creation, DBR schema with a DBT memo, and restoration of the previous work area. `:Add()` collects the object internally. The newly created DBR still has zero records. Recreating it saves its previous contents as `.~BR`. |
| `AddFields()`, `ChangeFields()`, `HasField()`, `CompStruct()` | New field definitions, data and memo preservation, and creation of `.~BF` and `.~BT` backups. If the backups already exist, the next migration stays in the temporary table `_-_-_-_-.DBF`. `HasField()` is case-sensitive. The installed library returns `NIL` from `ChangeFields()` and an empty array from `CompStruct()`, including a comparison with a missing field. |

The program supplies its own `WaitForKey()` for the final acknowledgment after `AddFields()`. Its last operation calls `:Show()` on an empty array. DOS immediately ends the program with the exit status previously set to 7. The result file ends before the return marker.

Run `python3 referenz/programm.py fall151` to compare with the stored results. For a fresh DOS run, configure `OOP_ROOT` as in case 148 and run `python3 referenz/programm.py --dos fall151`. Separate Python tests check restoration after failed writes, read-only access and competing locks. [Reference environment](../fall148/README.md) · [File integrity tests](../../../tests/test_oop_data.py)
