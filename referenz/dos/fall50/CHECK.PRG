#include "set.ch"
PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), cPaths := "ONE;TWO"
DirMake("DEF")
DirMake("ONE")
DirMake("TWO")
MakeDb("ROOT", 7)
DirChange("ONE")
MakeDb("DATA", 11)
MakeDb("ONLYONE", 12)
DirChange("..\TWO")
MakeDb("DATA", 21)
MakeDb("ONLYTWO", 22)
DirChange("..\DEF")
MakeDb("DATA", 31)
DirChange("..")
Emit(h,"initial default",Set(_SET_DEFAULT))
Emit(h,"initial path",Set(_SET_PATH))
SET DEFAULT TO DEF
SET PATH TO (cPaths)
Emit(h,"configured default",Set(_SET_DEFAULT))
Emit(h,"configured path",Set(_SET_PATH))
Emit(h,"cwd changed",Right(DirName(),3)=="DEF")
USE DATA
Emit(h,"first choice",ID)
USE
USE ONLYONE
Emit(h,"first path",ID)
USE
USE ONLYTWO
Emit(h,"second path",ID)
USE
Emit(h,"bare file default",File("DATA.DBF"))
Emit(h,"bare file path",File("ONLYTWO.DBF"))
Emit(h,"bare file cwd",File("ROOT.DBF"))
Emit(h,"explicit file cwd",File(".\ROOT.DBF"))
Emit(h,"relative file open default",FOpen("DATA.DBF"))
Emit(h,"relative file open path",FOpen("ONLYONE.DBF"))
Emit(h,"relative file size",FileSize("DATA.DBF"))
MakeDb("MADE", 41)
Emit(h,"created in default",File("DEF\MADE.DBF"))
Emit(h,"not created in cwd",File(".\MADE.DBF"))
USE ONLYONE
INDEX ON ID TO INDEX1
USE
Emit(h,"created index in default",File("DEF\INDEX1.NTX"))
SET DEFAULT TO
Emit(h,"default cleared",Set(_SET_DEFAULT))
SET PATH TO DEF;ONE;TWO
Emit(h,"literal semicolon list",Set(_SET_PATH))
USE ONLYONE INDEX INDEX1
SEEK 12
Emit(h,"index found through path",Found())
USE
SET PATH TO TWO,ONE
Emit(h,"literal comma terminates path",Set(_SET_PATH))
Emit(h,"Set returns previous",Set(_SET_PATH,"ONE,TWO"))
Emit(h,"comma in value separates paths",File("ONLYTWO.DBF"))
Emit(h,"spaces truncate path list",Set(_SET_PATH,"ONE; TWO"))
Emit(h,"truncated value",Set(_SET_PATH))
Emit(h,"second path skipped",File("ONLYTWO.DBF"))
SET PATH TO (cPaths)
SET DEFAULT TO ("def")
Emit(h,"dynamic default keeps casing",Set(_SET_DEFAULT))
Set(_SET_DEFAULT,NIL)
Emit(h,"NIL keeps default",Set(_SET_DEFAULT))
DirChange("DEF")
Emit(h,"relative paths follow active directory",File("DATA.DBF"))
Emit(h,"explicit relative name bypasses paths",File(".\DATA.DBF"))
DirChange("..")
SET DEFAULT TO
USE DATA
Emit(h,"after clear default",ID)
USE
SET PATH TO TWO
Emit(h,"literal path",Set(_SET_PATH))
USE DATA
Emit(h,"literal selection",ID)
USE
SET PATH TO
Emit(h,"clear path",Set(_SET_PATH))
USE ROOT
Emit(h,"cwd fallback",ID)
USE
FClose(h)
ErrorLevel(7)
RETURN
PROCEDURE MakeDb(cName,nID)
DbCreate(cName, {{"ID","N",4,0}})
USE (cName)
APPEND BLANK
REPLACE ID WITH nID
USE
RETURN
PROCEDURE Emit(h,cLabel,x)
LOCAL cType := ValType(x), c
DO CASE
CASE cType=="C"
 c:=x
CASE cType=="L"
 c:=IIf(x,"T","F")
OTHERWISE
 c:=LTrim(Str(x,10,0))
ENDCASE
FWrite(h,cLabel+"="+c+Chr(13)+Chr(10))
RETURN
