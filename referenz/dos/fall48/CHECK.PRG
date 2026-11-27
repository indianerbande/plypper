PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), f, d, cStart
SET DATE AMERICAN
SET CENTURY ON
d := CToD("02/29/2020")
Emit(h,"requested date",d)
cStart := DirName()
Emit(h,"initial path is absolute",Left(cStart,1)==Chr(92))
Emit(h,"make",DirMake("TESTDIR"))
Emit(h,"make duplicate",DirMake("TESTDIR"))
Emit(h,"make missing parent",DirMake("MISSING\SUB"))
Emit(h,"change missing",DirChange("MISSING"))
DbCreate("STATE.DBF", {{"ID","N",4,0}})
USE STATE
APPEND BLANK
REPLACE ID WITH 2
INDEX ON ID TO STATE
Emit(h,"change",DirChange("testdir"))
Emit(h,"name subdir",Right(DirName(),8))
REPLACE ID WITH 5
SEEK 5
Emit(h,"index stays active after directory change",Found())
USE
Emit(h,"remove current",DirRemove("."))
f := FCreate("STAMP.TXT")
FWrite(f, "test")
FClose(f)
Emit(h,"change to regular file",DirChange("STAMP.TXT"))
Emit(h,"stamp",SetFDaTi("STAMP.TXT",d,"12:34:57"))
Emit(h,"read date",FileDate("STAMP.TXT"))
Emit(h,"read time",FileTime("STAMP.TXT"))
Emit(h,"date only",SetFDaTi("STAMP.TXT",d))
Emit(h,"date only value",FileDate("STAMP.TXT"))
Emit(h,"date only time",TimeValid(FileTime("STAMP.TXT")))
Emit(h,"nil date explicit time",SetFDaTi("STAMP.TXT",NIL,"08:07:05"))
Emit(h,"nil date defaults to today",FileDate("STAMP.TXT")==Date())
Emit(h,"nil date time",FileTime("STAMP.TXT"))
Emit(h,"empty date valid time",SetFDaTi("STAMP.TXT",Ctod(""),"13:11:26"))
Emit(h,"after empty date",FileDate("STAMP.TXT")==Date())
Emit(h,"after empty time",FileTime("STAMP.TXT"))
Emit(h,"invalid hour",SetFDaTi("STAMP.TXT",d,"25:20:00"))
Emit(h,"after invalid time",FileTime("STAMP.TXT"))
Emit(h,"invalid stamp missing",SetFDaTi("MISSING",d,"12:34:56"))
Emit(h,"set archive",SetFAttr("STAMP.TXT",32))
Emit(h,"attr normal",FileAttr("STAMP.TXT"))
Emit(h,"set readonly",SetFAttr("STAMP.TXT",33))
Emit(h,"attr readonly",FileAttr("STAMP.TXT"))
Emit(h,"set normal",SetFAttr("STAMP.TXT",32))
Emit(h,"attribute missing",SetFAttr("MISSING",32))
Emit(h,"invalid attr logical",SetFAttr("STAMP.TXT",.T.))
Emit(h,"missing attr argument",SetFAttr("STAMP.TXT"))
Emit(h,"file valid present",FileValid("STAMP.TXT"))
Emit(h,"file valid absent",FileValid("MISSING"))
Emit(h,"file valid wildcard",FileValid("*.TXT"))
Emit(h,"file valid invalid name",FileValid("NO*.???"))
Emit(h,"cd parent",DirChange(".."))
Emit(h,"dir name restored",DirName()==cStart)
USE STATE INDEX STATE
SEEK 5
Emit(h,"updated index still in original directory",Found())
USE
Emit(h,"remove nonempty",DirRemove("TESTDIR"))
Emit(h,"read from parent",FileDate("TESTDIR\STAMP.TXT")==Date())
Emit(h,"rejects path even when file exists",FileValid("TESTDIR\STAMP.TXT"))
Emit(h,"invalid absent path",FileValid("ABSENT\STAMP.TXT"))
Emit(h,"valid reserved name syntax",FileValid("NUL"))
Emit(h,"invalid long stem",FileValid("ABCDEFGHI.TXT"))
Emit(h,"invalid long extension",FileValid("A.ABCD"))
Emit(h,"valid leading whitespace",FileValid(" A.TXT"))
Emit(h,"invalid interior space",FileValid("A B.TXT"))
Emit(h,"valid trailing dot",FileValid("A."))
Emit(h,"reenter testdir",DirChange("TESTDIR"))
Emit(h,"erase",FErase("STAMP.TXT"))
Emit(h,"leave testdir again",DirChange(".."))
Emit(h,"remove",DirRemove("TESTDIR"))
Emit(h,"remove missing",DirRemove("TESTDIR"))
FClose(h)
ErrorLevel(7)
RETURN
PROCEDURE Emit(h,cLabel,x)
LOCAL cType := ValType(x), c
DO CASE
CASE cType=="C"
 c:=x
CASE cType=="D"
 c:=DToS(x)
CASE cType=="N"
 c:=LTrim(Str(x,12,0))
CASE cType=="L"
 c:=IIf(x,"T","F")
ENDCASE
FWrite(h,cLabel+"="+cType+":"+c+Chr(13)+Chr(10))
RETURN
