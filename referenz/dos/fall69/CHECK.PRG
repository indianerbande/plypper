REQUEST DBFCDX
PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT")
RddSetDefault("DBFCDX")
DbCreate("STOCK",{{"CODE","C",6,0},{"QTY","N",4,0},{"LIVE","L",1,0}})
USE STOCK
APPEND BLANK
REPLACE CODE WITH "Z", QTY WITH 10, LIVE WITH .T.
APPEND BLANK
REPLACE CODE WITH "B", QTY WITH 20, LIVE WITH .F.
INDEX ON FIELD->CODE TAG ACTIVE FOR FIELD->LIVE .AND. !Deleted()
Emit(h,"active before",OrdName())
GO TOP
Emit(h,"first before",AllTrim(STOCK->CODE))
SEEK "B"
Emit(h,"B before",IIf(Found(),"yes","no"))
GO 2
REPLACE LIVE WITH .T.
SEEK "B"
Emit(h,"B after enable",IIf(Found(),"yes","no"))
REPLACE LIVE WITH .F.
SEEK "B"
Emit(h,"B after disable",IIf(Found(),"yes","no"))
GO 1
REPLACE LIVE WITH .F.
GO TOP
Emit(h,"empty after disable",IIf(Eof(),"yes","no"))
APPEND BLANK
REPLACE CODE WITH "C", LIVE WITH .T.
COMMIT
CLOSE DATABASES
USE STOCK
SET ORDER TO TAG ACTIVE
GO TOP
Emit(h,"first after reopen",AllTrim(STOCK->CODE))
DELETE
GO TOP
Emit(h,"deleted excluded",IIf(Eof(),"yes","no"))
GO 3
RECALL
GO TOP
Emit(h,"recalled included",AllTrim(STOCK->CODE))
CLOSE DATABASES
FClose(h)
ErrorLevel(7)
RETURN
STATIC PROCEDURE Emit(h,c,x)
FWrite(h,c+"="+x+Chr(13)+Chr(10))
RETURN
