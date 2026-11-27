REQUEST DBFCDX
PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT")
USE ITEMS VIA "DBFCDX"
Emit(h,"tags",OrdName(1)+"/"+OrdName(2)+"/"+OrdName(3))
Emit(h,"records",LastRec())
SET ORDER TO TAG BYNAME
SEEK "DELTA"
Emit(h,"source memo",ITEMS->NOTE)
SEEK "X173"
Emit(h,"seek name",ITEMS->QTY)
REPLACE NAME WITH "Z173", QTY WITH 800, NOTE WITH Replicate("abcdefgh",100)
COMMIT
CLOSE DATABASES
USE ITEMS VIA "DBFCDX"
SET ORDER TO TAG BYNAME
Emit(h,"old name absent",IIf(DbSeek("X173"),"no","yes"))
SEEK "Z173"
Emit(h,"memo bytes",Len(ITEMS->NOTE))
Emit(h,"memo exact",IIf(ITEMS->NOTE==Replicate("abcdefgh",100),"yes","no"))
Emit(h,"range at end",ITEMS->NAME)
SET ORDER TO TAG BYQTY
SEEK 800
Emit(h,"seek updated quantity",ITEMS->NAME)
SET ORDER TO TAG REVERSE
GO TOP
Emit(h,"descending first after update",ITEMS->QTY)
GO BOTTOM
Emit(h,"descending last",ITEMS->QTY)
SEEK -174
Emit(h,"descending neighbor",ITEMS->NAME)
CLOSE DATABASES
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h,c,x)
FWrite(h,c+"="+IIf(ValType(x)=="N",LTrim(Str(x)),x)+Chr(13)+Chr(10))
RETURN
