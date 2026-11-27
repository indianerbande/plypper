PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), a,b,x,y
a:=Stock()
Emit(h,"initial parent shared",ValType(a:nCommon))
a:nCommon:=30
Emit(h,"parent after assignment",a:nCommon)
a:nLocal:=10
b:=Special()
Emit(h,"child shared at creation",b:nCommon)
Emit(h,"child local at creation",ValType(b:nLocal))
b:nCommon:=40
Emit(h,"parent after child write",a:nCommon)
Emit(h,"child after child write",b:nCommon)
b:nLocal:=20
x:=a:New()
y:=b:New()
Emit(h,"parent instance shared",x:Class:nCommon)
y:Class:nCommon:=50
Emit(h,"parent after instance write",x:Class:nCommon)
Emit(h,"child after instance write",b:nCommon)
Emit(h,"parent local",a:nLocal)
Emit(h,"child local",b:nLocal)
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h,cLabel,x)
LOCAL c:=IIf(ValType(x)=="N",LTrim(Str(x)),IIf(x==NIL,"nil",x))
FWrite(h,cLabel+"="+c+Chr(13)+Chr(10))
RETURN
