PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), a, b, d, x
ErrorBlock({|err| Break(err)})
SetColor("W/B,N/W,N/N,N/N,W+/R")
a := Color()
Emit(out,"class",{a:ClassName(),Len(a),a:ColorStore,Attempt({||a:Color()}),Attempt({||a:Standard()}),Attempt({||a:Enhanced()})})
b := ColorNew()
Emit(out,"new default",{b:ClassName(),Attempt({||b:Color()}),Attempt({||b:Standard()}),Attempt({||b:Enhanced()})})
a:Init("GR+/B,W+/R")
Emit(out,"initial color",{a:Color(),a:Standard(),a:Enhanced(),a:Border(),a:Background(),a:UnSelected()})
Emit(out,"change standard",{Attempt({||a:Standard("N/G")}),a:Color(),a:Standard(),SetColor()})
Emit(out,"set method",{Attempt({||a:Set()}),SetColor(),a:Color()})
Emit(out,"write field",{Attempt({||a:Color:="W/G"}),a:Color(),SetColor()})
Emit(out,"argument",{Attempt({||a:Color("R/N,N/W,,,+W/N")}),a:Color(),SetColor()})
Emit(out,"mixed array",{Attempt({||AsArray("W/N,,R/G")}),Attempt({||AsArray("")}),Attempt({||AsArray()})})
Emit(out,"asarray other",{Attempt({||AsArray(" A , B ",",")}),Attempt({||AsArray("a|b|","|")}),Attempt({||AsArray("x,,")})})
b := ColorNew("r+/b,n/w,,,gr/n")
Emit(out,"new color",{b:Color(),b:Standard(),b:Enhanced(),b:Border(),b:Background(),b:UnSelected()})
Emit(out,"no-op write",{Attempt({||b:Color:=""}),b:Color()})
Emit(out,"partial",{Attempt({||b:Color:=",R/W,,W/N"}),b:Color()})
Emit(out,"apply",{b:Set(),SetColor()})
Emit(out,"raw delimiters",{AsArray(" X , Y ,,")})
a := ColorNew()
Emit(out,"assign standard",{Attempt({||a:Standard:="R/W"}),a:Color()})
Emit(out,"assign enhanced",{Attempt({||a:Enhanced:="B/N"}),a:Color()})
Emit(out,"assign border",{Attempt({||a:Border:="I"}),a:Color()})
Emit(out,"assign background",{Attempt({||a:Background:="w+/r"}),a:Color()})
Emit(out,"assign unselected",{Attempt({||a:UnSelected:="W*+/N"}),a:Color()})
Emit(out,"read numeric",{ColorNew("1/2,3/4"):Color(),SetColor()})
Emit(out,"apply empty",{ValType(Color():Set()),SetColor()})
Emit(out,"initial no args",{ValType(a:Init()),a:Color()})
Emit(out,"set with arg",{a:Set("W/R"),a:Color(),SetColor()})
FClose(out)
ErrorLevel(7)
RETURN

STATIC FUNCTION Attempt(block)
LOCAL caught, result
BEGIN SEQUENCE
   result := Eval(block)
RECOVER USING caught
   result := caught:Subsystem+"/"+LTrim(Str(caught:SubCode))+"/"+caught:Operation
END SEQUENCE
RETURN result

STATIC PROCEDURE Emit(out,label,value)
LOCAL s := "", t := ValType(value), i
IF t == "A"
   FOR i := 1 TO Len(value)
      Emit(out,label,value[i])
   NEXT
   RETURN
ENDIF
DO CASE
CASE t == "C"
   s := value
CASE t == "N"
   s := LTrim(Str(value))
CASE t == "L"
   s := IIf(value,"T","F")
ENDCASE
FWrite(out,label+"="+t+":"+s+Chr(13)+Chr(10))
RETURN
