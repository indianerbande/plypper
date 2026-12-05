#include "ORD.CH"
REQUEST DBFNTX, DBFCDX

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT")
USE FOX VIA "DBFCDX" EXCLUSIVE
SET ORDER TO TAG BYCODE
Emit(h,"flag", DbOrderInfo(DBOI_CUSTOM))
GO TOP
DO WHILE !Eof()
   Emit(h,"key", {DbOrderInfo(DBOI_KEYVAL),RecNo()})
   SKIP
ENDDO
USE
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(out,label,value)
FWrite(out,label+"|"+Describe(value)+Chr(13)+Chr(10))
RETURN
STATIC FUNCTION Describe(value)
LOCAL kind := ValType(value), result := "", n
DO CASE
CASE kind == "C"
   result := value
CASE kind == "N"
   result := LTrim(Str(value,20,2))
CASE kind == "A"
   FOR n := 1 TO Len(value)
      result += "{"+Describe(value[n])+"}"
   NEXT
CASE kind == "D"
   result := DToS(value)
CASE kind == "L"
   result := IIf(value,"T","F")
ENDCASE
RETURN kind+"/"+result
