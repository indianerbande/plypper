REQUEST DBFCDX
PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT")
USE STOCK VIA "DBFCDX"
Emit(h,"structural alone",OrdName(1)+"/"+OrdName(2))
SET INDEX TO LOOKUP
Emit(h,"external and structural",OrdName(1)+"/"+OrdName(2))
SEEK 30
Emit(h,"updated external seek",AllTrim(STOCK->CODE))
REPLACE QTY WITH 40
COMMIT
CLOSE DATABASES
USE STOCK VIA "DBFCDX" INDEX LOOKUP
Emit(h,"order with USE INDEX",OrdName())
SEEK 40
Emit(h,"reopened external seek",AllTrim(STOCK->CODE))
SET ORDER TO TAG BYCODE
SEEK "F"
Emit(h,"reopened structural seek",LTrim(Str(STOCK->QTY)))
CLOSE DATABASES
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h,c,x)
FWrite(h,c+"="+x+Chr(13)+Chr(10))
RETURN
