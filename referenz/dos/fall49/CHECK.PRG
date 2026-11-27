PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), n := 6, z := 0, c := "bad", a := {10,20}, x := NIL, l := .T.
LOCAL old := ErrorBlock(), item := ErrorNew()
Emit(h,"new defaults",StrValue(item))
ErrorBlock({|e| Break(e)})
Try(h,"add", {| | n + c})
Try(h,"equals mixed", {| | n = c})
Try(h,"exact mixed", {| | n == c})
Try(h,"not equal mixed", {| | n <> c})
Try(h,"compared to NIL", {| | n = x})
Try(h,"less equal", {| | n <= c})
Try(h,"greater", {| | n > c})
Try(h,"greater equal", {| | n >= c})
Try(h,"and invalid left", {| | c .AND. l})
Try(h,"and invalid right", {| | l .AND. c})
Try(h,"or invalid", {| | c .OR. l})
Try(h,"subtract", {| | n - c})
Try(h,"multiply", {| | n * c})
Try(h,"divide type", {| | n / c})
Try(h,"divide zero", {| | n / z})
Try(h,"modulo zero", {| | n % z})
Try(h,"modulo type", {| | n % c})
Try(h,"power type", {| | n ^ c})
Try(h,"negate type", {| | -c})
Try(h,"not type", {| | .NOT. c})
Try(h,"less type", {| | n < c})
Try(h,"find type", {| | n $ c})
Try(h,"array range", {| | a[3]})
Try(h,"array zero", {| | a[0]})
Try(h,"array fraction", {| | a[1.9]})
Try(h,"array write range", {| | a[3] := 12})
Try(h,"array write bad index", {| | a[c] := 12})
Try(h,"array write scalar", {| | n[1] := 12})
Try(h,"array subscript type", {| | a[c]})
Try(h,"indexing scalar", {| | n[1]})
Try(h,"eval nonblock", {| | Eval(c)})
Try(h,"abs nonnumber", {| | Abs(c)})
Try(h,"length nonstring", {| | Len(n)})
Try(h,"unknown member", {| | item:DOESNOTEXIST})
ErrorBlock({|e| 77})
Try(h,"substituted add", {| | n + c})
Try(h,"substituted divide", {| | n / z})
ErrorBlock(old)
FClose(h)
ErrorLevel(7)
RETURN

FUNCTION StrValue(e)
LOCAL cArgs := ValType(e:Args), i, v
IF cArgs=="A"
 cArgs += LTrim(Str(Len(e:Args),5,0))
 FOR i := 1 TO Len(e:Args)
  v := e:Args[i]
  cArgs += ":" + ValType(v)
  IF ValType(v)=="N"
   cArgs += LTrim(Str(v,5,0))
  ENDIF
 NEXT
ENDIF
RETURN e:Operation + "|" + e:Description + "|" + e:Subsystem + "|" + ;
 LTrim(Str(e:GenCode,5,0)) + "|" + LTrim(Str(e:SubCode,5,0)) + "|" + ;
 LTrim(Str(e:Severity,5,0)) + "|" + IIf(e:CanSubstitute,"S","-") + ;
 IIf(e:CanDefault,"D","-") + IIf(e:CanRetry,"R","-") + "|" + cArgs

PROCEDURE Try(h,cLabel,b)
LOCAL v
BEGIN SEQUENCE
 v := Eval(b)
 IF ValType(v)=="N"
    Emit(h,cLabel,LTrim(Str(v,10,0)))
 ELSE
    Emit(h,cLabel,ValType(v))
 ENDIF
RECOVER USING v
 Emit(h,cLabel,StrValue(v))
END SEQUENCE
RETURN

PROCEDURE Emit(h,cLabel,c)
FWrite(h,cLabel+"="+c+Chr(13)+Chr(10))
RETURN
