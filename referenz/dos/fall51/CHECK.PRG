#include "set.ch"
PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), d, cLong := "ABC", cShort := "AB"
Emit(h,"initial exact",Set(_SET_EXACT))
Emit(h,"initial decimals",Set(_SET_DECIMALS))
Emit(h,"initial date format",Set(_SET_DATEFORMAT))
Emit(h,"initial epoch",Set(_SET_EPOCH))
Emit(h,"initial exclusive",Set(_SET_EXCLUSIVE))
Emit(h,"initial softseek",Set(_SET_SOFTSEEK))
Emit(h,"initial unique",Set(_SET_UNIQUE))
Emit(h,"initial deleted",Set(_SET_DELETED))
Emit(h,"initial confirm",Set(_SET_CONFIRM))
Emit(h,"initial escape",Set(_SET_ESCAPE))
Emit(h,"logical string",Set(_SET_EXACT,"ON"))
Emit(h,"logical string after",Set(_SET_EXACT))
Emit(h,"logical string invalid",Set(_SET_EXACT,"maybe"))
Emit(h,"logical invalid after",Set(_SET_EXACT))
Set(_SET_EXACT,"ONWARD")
Emit(h,"logical accepts ON prefix",Set(_SET_EXACT))
Set(_SET_EXACT," ON ")
Emit(h,"logical rejects leading spaces",Set(_SET_EXACT))
Set(_SET_EXACT,.T.)
Emit(h,"logical numeric invalid",Set(_SET_EXACT,0))
Emit(h,"logical numeric after",Set(_SET_EXACT))
Emit(h,"logical off mixed case",Set(_SET_EXACT,"oFf"))
Emit(h,"logical after off",Set(_SET_EXACT))
SET EXACT ON
Emit(h,"after exact command",Set(_SET_EXACT))
Emit(h,"set decimals",Set(_SET_DECIMALS,5.7))
Emit(h,"fractional decimals stored",Set(_SET_DECIMALS))
SET DECIMALS TO 3
Emit(h,"decimals through command",Set(_SET_DECIMALS))
Emit(h,"epoch through setter",Set(_SET_EPOCH,1940))
Emit(h,"epoch through getter",Set(_SET_EPOCH))
SET DATE GERMAN
Emit(h,"date command format",Set(_SET_DATEFORMAT))
Emit(h,"date format setter",Set(_SET_DATEFORMAT,"yyyy-mm-dd"))
Emit(h,"date getter after setter",Set(_SET_DATEFORMAT))
d := CToD("39-01-02")
Emit(h,"epoch changes parsed value",DToS(d))
Emit(h,"date output after option",DToC(d))
SET CENTURY OFF
Emit(h,"century command format",Set(_SET_DATEFORMAT))
SET SOFTSEEK ON
SET UNIQUE ON
SET DELETED ON
SET CONFIRM ON
SET ESCAPE OFF
SET EXCLUSIVE OFF
Emit(h,"softseek via command",Set(_SET_SOFTSEEK))
Emit(h,"unique via command",Set(_SET_UNIQUE))
Emit(h,"deleted via command",Set(_SET_DELETED))
Emit(h,"confirm via command",Set(_SET_CONFIRM))
Emit(h,"escape via command",Set(_SET_ESCAPE))
Emit(h,"exclusive via command",Set(_SET_EXCLUSIVE))
Emit(h,"reset softseek",Set(_SET_SOFTSEEK,.F.))
Emit(h,"reset deleted",Set(_SET_DELETED,.F.))
Emit(h,"exact comparison before reset",cLong=cShort)
Set(_SET_EXACT,.F.)
Emit(h,"comparison after runtime setter",cLong=cShort)
Set(_SET_EXCLUSIVE,.T.)
DbCreate("OPTIONS.DBF", {{"ID","N",4,0}})
USE OPTIONS
APPEND BLANK
REPLACE ID WITH 2
DELETE
APPEND BLANK
REPLACE ID WITH 5
GO TOP
Emit(h,"first physical record",RecNo())
Set(_SET_DELETED,.T.)
GO TOP
Emit(h,"deleted record skipped",RecNo())
USE
Emit(h,"empty date format previous",Set(_SET_DATEFORMAT,""))
Emit(h,"empty date format stored",Set(_SET_DATEFORMAT))
FClose(h)
ErrorLevel(7)
RETURN
PROCEDURE Emit(h,cLabel,x)
LOCAL cType := ValType(x), c
DO CASE
CASE cType=="C"
 c:=x
CASE cType=="N"
 c:=LTrim(Str(x,12,0))
CASE cType=="L"
 c:=IIf(x,"T","F")
OTHERWISE
 c:=""
ENDCASE
FWrite(h,cLabel+"="+cType+":"+c+Chr(13)+Chr(10))
RETURN
