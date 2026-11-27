REQUEST DBFCDX
PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT")
USE STOCK VIA "DBFCDX"
SET ORDER TO TAG ACTIVE
GO TOP
Emit(h,"filter survives",AllTrim(STOCK->CODE))
GO 2
REPLACE LIVE WITH .T.
SEEK "B"
Emit(h,"updated row included",AllTrim(STOCK->CODE))
REPLACE LIVE WITH .F.
SEEK "B"
Emit(h,"updated row excluded",IIf(Found(),"no","yes"))
CLOSE DATABASES
USE STOCK VIA "DBFCDX"
SET ORDER TO TAG ACTIVE
GO TOP
Emit(h,"after reopening",AllTrim(STOCK->CODE))
CLOSE DATABASES
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h,c,x)
FWrite(h,c+"="+x+Chr(13)+Chr(10))
RETURN
