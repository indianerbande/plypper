PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), p, v
SET DECIMALS TO 4
Emit(h,"initial precision",GetPrec())
Num(h,"acot negative",ACot(-1))
Num(h,"acot zero",ACot(0))
Num(h,"acot positive",ACot(1))
Num(h,"acot half",ACot(.5))
FOR p:=1 TO 16 STEP 3
 Emit(h,"set "+LTrim(Str(p)),SetPrec(p))
 Emit(h,"get",GetPrec())
 Num(h,"sin",Sin(.12345))
 Num(h,"cos",Cos(.12345))
 Num(h,"atan",ATan(.12345))
 Num(h,"acot",ACot(.12345))
 Num(h,"atan2",ATn2(.12345,.74))
 Num(h,"pi",Pi())
NEXT
SetPrec(5)
Emit(h,"invalid zero",SetPrec(0))
Emit(h,"get zero",GetPrec())
Emit(h,"invalid 17",SetPrec(17))
Emit(h,"get 17",GetPrec())
Emit(h,"decimal precision",SetPrec(3.9))
Emit(h,"get decimal precision",GetPrec())
Emit(h,"low-byte overflow",SetPrec(260))
Emit(h,"get overflow precision",GetPrec())
SetPrec(5)
Emit(h,"missing precision",SetPrec())
Emit(h,"get missing precision",GetPrec())
Num(h,"atan2 origin",ATn2(0,0))
Num(h,"atan2 positive x",ATn2(0,1))
Num(h,"atan2 negative x",ATn2(0,-1))
Num(h,"atan2 positive y",ATn2(1,0))
Num(h,"atan2 negative y",ATn2(-1,0))
Num(h,"atan2 quadrant 2",ATn2(1,-1))
Num(h,"atan2 quadrant 3",ATn2(-1,-1))
Num(h,"tangent",Tan(.25))
Num(h,"cotangent",Cot(.25))
Num(h,"asin",Asin(.5))
Num(h,"acos",Acos(.5))
SET DECIMALS TO 7
v := Sin(1)
Num(h,"log10 seven places",Log10(3))
Num(h,"degrees seven places",RToD(.5))
Num(h,"radians seven places",DToR(45))
SET DECIMALS TO 3
Num(h,"old value retains places",v)
Num(h,"new value has three places",Sin(1))
FClose(h)
ErrorLevel(7)
RETURN
PROCEDURE Num(h,c,v)
FWrite(h,c+"="+LTrim(Str(v))+"/"+LTrim(Str(v,24,12))+Chr(13)+Chr(10))
RETURN
PROCEDURE Emit(h,c,x)
IF ValType(x)=="N"
 x:=LTrim(Str(x))
ENDIF
FWrite(h,c+"="+x+Chr(13)+Chr(10))
RETURN
