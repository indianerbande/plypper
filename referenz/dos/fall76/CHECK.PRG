PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), cFirst:="ABC", nSecond:=1
MEMVAR GetList
PRIVATE GetList:={}
Emit(h,"count initial",CountGets())
Emit(h,"current initial",CurrentGet())
Emit(h,"row initial",GetFldRow())
@ 2,4 GET cFirst VALID Capture(h)
@ 4,9 GET nSecond PICTURE "999" VALID Capture(h)
Emit(h,"count posted",CountGets())
Emit(h,"posted row two",GetFldRow(2))
Emit(h,"posted col two",GetFldCol(2))
Emit(h,"posted name two",GetFldVar(2))
Emit(h,"invalid get number",GetFldVar(99))
Emit(h,"current before read",CurrentGet())
KEYBOARD Chr(13)+Chr(13)
READ
Emit(h,"count after read",CountGets())
Emit(h,"current after read",CurrentGet())
Emit(h,"row after read",GetFldRow())
FClose(h)
ErrorLevel(7)
RETURN
STATIC FUNCTION Capture(h)
Emit(h,"valid count",CountGets())
Emit(h,"valid current",CurrentGet())
Emit(h,"valid row",GetFldRow())
Emit(h,"valid col",GetFldCol())
Emit(h,"valid name",GetFldVar())
RETURN .T.

STATIC PROCEDURE Emit(h,k,v)
LOCAL t:=ValType(v), s:=""
DO CASE
CASE t=="N"
 s:=LTrim(Str(v,22,8))
CASE t=="C"
 s:=v
CASE t=="L"
 s:=IIf(v,"yes","no")
ENDCASE
FWrite(h,k+"="+t+":"+s+Chr(13)+Chr(10))
RETURN
