#include "ct.ch"
#include "set.ch"

PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), n, ticks, old, err
FIELD SCORE
DbCreate("SCORES",{{"SCORE","N",4,0}})
USE SCORES NEW EXCLUSIVE
APPEND BLANK
REPLACE SCORE WITH 2
APPEND BLANK
REPLACE SCORE WITH 1
INDEX ON SCORE TO BYSCORE
USE
CSetRdOnly(.T.)
USE SCORES NEW ALIAS S INDEX BYSCORE
DbGoTop()
LogVal(h,"alias",Alias())
LogVal(h,"index",IndexKey(1))
LogVal(h,"first sorted",FieldGet(1))
old := ErrorBlock({|e| Break(e)})
BEGIN SEQUENCE
 FieldPut(1,7)
 LogVal(h,"readonly update","accepted")
RECOVER USING err
 LogVal(h,"readonly error",err:GenCode)
 LogVal(h,"readonly RDD error",err:SubCode)
 LogVal(h,"readonly subsystem",err:SubSystem)
 LogVal(h,"readonly operation",err:Operation)
 LogVal(h,"readonly can default",err:CanDefault)
 LogVal(h,"readonly can retry",err:CanRetry)
END SEQUENCE
ErrorBlock(old)
LogVal(h,"value after update",FieldGet(1))
USE
LogVal(h,"previous readonly",CSetRdOnly(.F.))
SetCursor(0)
SetCursor()
LogVal(h,"reset cursor",Set(_SET_CURSOR))
LogVal(h,"timer initial",SetTic())
LogVal(h,"ticks inactive",GetTic())
LogVal(h,"timer enable",SetTic(.T.))
n := GetTic()
DO WHILE GetTic() == n
ENDDO
ticks := GetTic()
LogVal(h,"timer running",SetTic())
LogVal(h,"timer advanced",ticks>n)
LogVal(h,"timer disable",SetTic(.F.))
LogVal(h,"timer disabled",SetTic())
LogVal(h,"inactive ticks zero",GetTic()==0)
LogVal(h,"restart",SetTic(.T.))
LogVal(h,"restart near zero",GetTic()<20)
SetTic(.F.)
LogVal(h,"ANSI driver",IsAnsi())
SetTime("17:35:12:50")
LogVal(h,"clock switch type",ValType(ShowTime(0,0,.T.)))
MilliSec(150)
LogVal(h,"clock displayed",CharOdd(ScreenStr(0,0,5)))
LogVal(h,"clock release type",ValType(ShowTime()))
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE LogVal(h,label,x)
LOCAL value:=ValType(x)
DO CASE
CASE value=="N"
 value:=LTrim(Str(x))
CASE value=="L"
 value:=IIf(x,"T","F")
CASE value=="C"
 value:=x
ENDCASE
FWrite(h,label+"="+value+Chr(13)+Chr(10))
RETURN
