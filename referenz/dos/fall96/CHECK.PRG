#include "DIRECTRY.CH"

PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), f, a
f := FCreate("FIRST.DAT")
FWrite(f, "ABC")
FClose(f)
f := FCreate("SECOND.DAT")
FWrite(f, "XY")
FClose(f)
SETFATTR("SECOND.DAT", 33)
f := FCreate("NOEXT")
FClose(f)
DIRMAKE("SUBDIR")

a := Directory("first.dat")
Emit(h, "record width", LTrim(Str(Len(a[1]))))
Emit(h, "name", a[1, F_NAME])
Emit(h, "size", LTrim(Str(a[1, F_SIZE])))
Emit(h, "date uses file stamp", IIf(a[1, F_DATE] == FileDate("FIRST.DAT"), "yes", "no"))
Emit(h, "time uses file stamp", IIf(a[1, F_TIME] == FileTime("FIRST.DAT"), "yes", "no"))
Emit(h, "attributes", a[1, F_ATTR])
Emit(h, "ordinary files", LTrim(Str(Len(Directory("*.DAT")))))
Emit(h, "read-only attributes", Directory("SECOND.DAT")[1, F_ATTR])
Emit(h, "ordinary directory", LTrim(Str(Len(Directory("subdir")))))
Emit(h, "directory attributes", Directory("subdir", "d")[1, F_ATTR])
Emit(h, "missing mask", LTrim(Str(Len(Directory("MISSING.*")))))
Emit(h, "question mark", LTrim(Str(Len(Directory("F?RST.DAT")))))
Emit(h, "extensionless", Directory("NOEXT.*")[1, 1])

FileSeek("FIRST.DAT")
Directory("SECOND.DAT", "H")
Emit(h, "file search retained", LTrim(Str(FileSize())))
SETFATTR("SECOND.DAT", 32)
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h, cLabel, cValue)
FWrite(h, cLabel + "=" + cValue + Chr(13) + Chr(10))
RETURN
