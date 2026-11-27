PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), o:=Diamond():New(3)
Emit(h,"default parent branch",o:Branch())
Emit(h,"second parent wins over ancestor",o:Label())
Emit(h,"explicit root",o:Root:Label())
Emit(h,"explicit left",o:LeftArm:Branch())
Emit(h,"explicit right",o:RightArm:Branch())
Emit(h,"explicit right in method",o:Chosen())
Emit(h,"super branch",o:Super:Branch())
Emit(h,"super label",o:Super:Label())
Emit(h,"kind of left",o:IsKindOf(LeftArm()))
Emit(h,"kind of right",o:IsKindOf(RightArm()))
Emit(h,"kind of root",o:IsKindOf(Root()))
Emit(h,"left updates root field",o:LeftArm:Increment())
Emit(h,"right sees root field",o:RightArm:Current())
Emit(h,"right updates same field",o:RightArm:Increment())
Emit(h,"common field",o:Current())
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h,cLabel,x)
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
