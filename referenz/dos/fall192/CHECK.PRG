PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), a, b, d, x
ErrorBlock({|err| Break(err)})
SetColor("W/B,N/W,N/N,N/N,W+/R")
SET EXCLUSIVE OFF
a := SystemSett()
Emit(out,"bare",{a:ClassName(),Len(a),a:Exact,a:Color,a:Wrap,ValType(a:GetSetup())})
b := SetNew()
Emit(out,"saved",{b:ClassName(),Len(b),b:Exact,b:Color,b:Wrap,b:Cursor,b:DecimAls,b:Date,b:TypeAhead})
Set(1,.T.)
SetColor("R/B,N/W,N/N,N/N,W+/R")
SetCursor(0)
Emit(out,"switched",{Set(1),SetColor(),SetCursor()})
Emit(out,"restore",ValType(b:RestoreSetup()))
Emit(out,"restored",{Set(1),SetColor(),SetCursor()})
Emit(out,"write field",{Attempt({||b:Exact:=.T.}),b:Exact,Set(1)})
Emit(out,"restore edited",ValType(b:RestoreSetup()))
Emit(out,"adjusted",Set(1))
Emit(out,"all fields",{b:Exact,b:Fixed,b:Decimals,b:Date,b:Epoch,b:Path,b:Default,b:Exclusive,b:SoftSeek,b:Unique,;
b:Deleted,b:Cancel,b:Debugger,b:TypeAhead,b:Color,b:Cursor,b:Console,b:Alternate,b:AlternFile,b:Device,b:Printer,;
b:PrinterFile,b:Margin,b:Bell,b:Confirm,b:Escape,b:Insert,b:ReadExit,b:Intensity,b:Scoreboard,b:DelimOnOff,;
b:Delimiters,b:Wrap,b:MessageLine,b:MessageCenter})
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
