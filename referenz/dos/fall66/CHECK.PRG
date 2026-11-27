REQUEST DBFCDX
PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), i
RddSetDefault("DBFCDX")
DbCreate("ITEMS",{{"NAME","C",12,0},{"QTY","N",4,0},{"NOTE","M",10,0}},"DBFCDX")
USE ITEMS VIA "DBFCDX"
APPEND BLANK
REPLACE NAME WITH "BETA", QTY WITH 20, NOTE WITH "memo beta"
APPEND BLANK
REPLACE NAME WITH "ALFA", QTY WITH 30, NOTE WITH "memo alfa"
APPEND BLANK
REPLACE NAME WITH "GAMMA", QTY WITH 10, NOTE WITH "memo gamma"
INDEX ON NAME TAG BYNAME
INDEX ON QTY TAG BYQTY
Emit(h,"driver",RddName())
Emit(h,"orders",OrdName(1)+"/"+OrdName(2)+"/"+OrdName(3))
SET ORDER TO TAG BYNAME
Emit(h,"name order",OrdName())
Dump(h,"name sorted")
SEEK "BETA"
Emit(h,"found name",NAME)
REPLACE NAME WITH "DELTA", QTY WITH 5, NOTE WITH "memo changed"
COMMIT
Dump(h,"name after change")
SET ORDER TO TAG BYQTY
Emit(h,"quantity order",OrdName())
Dump(h,"quantity sorted")
SEEK 5
Emit(h,"found quantity",NAME)
Emit(h,"memo after change",NOTE)
CLOSE DATABASES
USE ITEMS VIA "DBFCDX"
Emit(h,"tags after reopen",OrdName(1)+"/"+OrdName(2)+"/"+OrdName(3))
SET ORDER TO TAG BYNAME
Emit(h,"old name found",IIf(DbSeek("BETA"),"yes","no"))
Emit(h,"new name found",IIf(DbSeek("DELTA"),"yes","no"))
FOR i:=1 TO 240
   APPEND BLANK
   REPLACE NAME WITH "X"+StrZero(i,3), QTY WITH -i
NEXT
INDEX ON QTY TAG REVERSE DESCENDING
COMMIT
Emit(h,"large record count",LastRec())
Emit(h,"descending tag",OrdName())
GO TOP
Emit(h,"descending first",QTY)
GO BOTTOM
Emit(h,"descending last",QTY)
SEEK -173
Emit(h,"descending seek",NAME)
CLOSE DATABASES
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Dump(h,c)
LOCAL s:=""
GO TOP
DO WHILE !Eof()
   s+=AllTrim(NAME)+"/"+LTrim(Str(QTY))+","
   SKIP
ENDDO
Emit(h,c,s)
RETURN

STATIC PROCEDURE Emit(h,c,x)
FWrite(h,c+"="+IIf(ValType(x)=="N",LTrim(Str(x)),x)+Chr(13)+Chr(10))
RETURN
