#include "CLASS(Y).CH"
PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), value, index, block := {|n| n+1}
   LOCAL values := { block, NIL, 2, .T., "abc", {1,2}, CToD(""), 1.25 }
   ErrorBlock({|err| Failed(h, err)})
   FOR index := 1 TO Len(values)
      value := values[index]
      FWrite(h,LTrim(Str(index))+"="+ValType(value)+"/"+value:ClassName+"/"+LTrim(Str(value:ClassH))+Chr(13)+Chr(10))
   NEXT
   FWrite(h,"class="+("abc"):Class:Name+Chr(13)+Chr(10))
   FWrite(h,"size="+LTrim(Str(("abc"):Size()))+Chr(13)+Chr(10))
   FWrite(h,"block="+LTrim(Str(block:Eval(4)))+Chr(13)+Chr(10))
   FWrite(h,"nil="+ValType((NIL):Eval(4))+Chr(13)+Chr(10))
   FWrite(h,"symbol="+Symbol():New("Twice"):Name+Chr(13)+Chr(10))
   FWrite(h,"symbol-exec="+LTrim(Str(Symbol():Twice:Exec(6)))+Chr(13)+Chr(10))
   FWrite(h,"symbol-equal="+IIf(Symbol():Twice:IsEqual(Symbol():New("TWICE")),"yes","no")+Chr(13)+Chr(10))
   FWrite(h,"symbol-perform="+Symbol():Twice:Perform(Symbol():Name)+Chr(13)+Chr(10))
   FWrite(h,"class-handle="+LTrim(Str(Class():ClassH))+Chr(13)+Chr(10))
   FClose(h)
   ErrorLevel(7)
RETURN

STATIC PROCEDURE Failed(h, err)
   FWrite(h, "error="+err:subsystem+"/"+LTrim(Str(err:subCode))+"/"+err:operation+"/"+err:description+Chr(13)+Chr(10))
   FClose(h)
   ErrorLevel(7)
   QUIT
RETURN

FUNCTION Twice(n)
RETURN n * 2
