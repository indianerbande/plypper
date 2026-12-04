# Case 147 — TPC.LIB files and directory selection

[Deutsch](README.de.md)

The original DOS program checks file signatures against misleading extensions, all recognized suffixes, missing files, directory creation, file masks and the eight-column filename format. It reconstructs paths from a CP437 directory tree and exercises the recursive scanner. The database check reads a field expression in a second work area and verifies the caller's alias and record number.

Both file pickers run under DOS. The case checks selection and cancellation, the empty-mask result of `GETFILE()`, the filename and path displayed by the `FSELDATACF()` callback, its return codes and the directory progress message. The `FILESELECT()` test sends Enter and Escape with `KEYSEC()` after the dialog opens.

| Call | Behavior |
| --- | --- |
| `ISDBF(file)`, `KINDOFFILE(file)` | Read the binary signature first. A text file named `.EXE` is classified as an executable. A file starting with byte 131 is classified as DBASEMEMO regardless of its extension. Extension comparisons preserve case. |
| `PATHVALID(path[, create])` | Check a directory or create its missing parents. In Plypper, a relative name starts in the program's working directory. Failure returns false and leaves the current directory in place. |
| `PICKFIELD(record, expression[, alias])` | Evaluate a Clipper expression on the specified record. A call without an open table returns NIL. |
| `GETFILE([top,left,bottom,right,mask])` | Open the compact file and directory chooser. Selection returns the full path, Escape returns `"*"` and an unmatched mask returns `"?"`. |
| `FILESELECT([mask])` | Open the file, directory and drive lists. Left and Right switch lists and Enter selects an item. Escape returns an empty string. |
| `LAUFWERKE()`, `GETMEDIA()` | Return the available DOS drive letters as a string and the selectable drive labels as an array, respectively. Hosts without drive letters return an empty list of selectable drives. |
| `GETFILES([directory,mask])` | Concatenate directory and mask. Include the trailing separator in an explicit directory. A name without a dot is displayed after eight spaces and a dot. |
| `GETPATHES([root])`, `WHOLEPATH(tree,position)` | Enumerate a directory tree and reconstruct a path with its trailing separator from a one-based row. The default tree in Plypper starts at the program's working directory. A drive-qualified Windows argument selects the drive root. |
| `SCANPATH(directory[,indent,connector])`, `LOOKING4(path,row)`, `FSELDATACF(mode,item,row)` | The scanner appends to the caller's `PRIVATE PATHLIST`. The selection callback reads `PRIVATE DATEIEN` and `_PFAD`. |

Plypper returns existing host paths with their original file names, including spaces and long names. The tree skips symbolic links. Directory enumeration and available drives depend on the host. The extra host test navigates both dialogs with queued keys and checks that they restore the screen.

```sh
python3 referenz/programm.py fall147
python3 referenz/programm.py --dos fall147
python3 -m unittest discover -s tests -p test_tpc_files.py
```
