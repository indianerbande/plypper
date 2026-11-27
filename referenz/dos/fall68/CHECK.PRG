REQUEST DBFCDX
PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT")
RddSetDefault("DBFCDX")
DbCreate("STOCK",{{"CODE","C",6,0},{"QTY","N",4,0}})
USE STOCK
APPEND BLANK
REPLACE CODE WITH "Z", QTY WITH 10
APPEND BLANK
REPLACE CODE WITH "B", QTY WITH 20
INDEX ON CODE TAG BYCODE
INDEX ON QTY TAG BYQTY TO LOOKUP
Emit(h,"tags after creation",OrdName(1)+"/"+OrdName(2))
Emit(h,"order after creation",OrdName())
CLOSE DATABASES
USE STOCK
Emit(h,"reopened tags",OrdName(1)+"/"+OrdName(2))
SET INDEX TO LOOKUP
Emit(h,"reopened external",OrdName(1)+"/"+OrdName(2))
Emit(h,"current after external",OrdName())
SET ORDER TO TAG BYQTY
SEEK 10
Emit(h,"seek external",AllTrim(STOCK->CODE))
REPLACE CODE WITH "F", QTY WITH 30
COMMIT
SEEK 30
Emit(h,"updated external",AllTrim(STOCK->CODE))
SET ORDER TO TAG BYCODE
SEEK "F"
Emit(h,"updated structural",LTrim(Str(STOCK->QTY)))
SET INDEX TO
Emit(h,"after clear",OrdName(1)+"/"+OrdName(2))
Emit(h,"current after clear",OrdName())
CLOSE DATABASES
FClose(h)
ErrorLevel(7)
RETURN
STATIC PROCEDURE Emit(h,c,x)
FWrite(h,c+"="+x+Chr(13)+Chr(10))
RETURN
