PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), a, b, c
Emit(h,"initial class total",Stock():nTotal)
a:=Stock():New()
b:=Stock():New()
Emit(h,"first sees both",a:Counted())
Emit(h,"second sees both",b:Class:nTotal)
Emit(h,"class bumped",Stock():Bump(3))
Emit(h,"first after class method",a:Class:nTotal)
Emit(h,"child initial total",Special():nTotal)
c:=Special():New()
Emit(h,"child after instance",c:Counted())
Emit(h,"parent after child",a:Counted())
Emit(h,"inherited class method",Special():Bump(6))
Emit(h,"parent local stays",Stock():nTotal)
Stock():nTotal:=40
Emit(h,"instance sees class write",b:Class:nTotal)
Emit(h,"child local stays",Special():nTotal)
Emit(h,"class factory stable",Stock():nTotal)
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
