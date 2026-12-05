REQUEST DBFMDX

PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), i
FIELD CODE, QTY, STAMP
ErrorBlock({|err| Fail(err)})
SET DATE AMERICAN
SET EPOCH TO 1900
RddSetDefault("DBFMDX")
USE ITEMS SHARED
SET INDEX TO ITEMS,LOOKUP
SET ORDER TO TAG BYCODE
DbSeek("X009")
Mark(out,"before")
IF ! RLock()
   ErrorLevel(1)
   RETURN
ENDIF
REPLACE CODE WITH "X000", QTY WITH -56.75
COMMIT
UNLOCK
DbSeek("X000")
Mark(out,"changed")
SET ORDER TO TAG ACTIVE
DbSeek("X000")
Mark(out,"condition changed")
APPEND BLANK
REPLACE CODE WITH "YEW", QTY WITH 19.25, STAMP WITH CToD("01/01/95")
COMMIT
UNLOCK
DbSeek("YEW")
Mark(out,"condition added")
SET ORDER TO TAG EXTQTY
DbSeek(19.25)
Mark(out,"external added")
GO 141
IF ! RLock()
   ErrorLevel(2)
   RETURN
ENDIF
DELETE
COMMIT
UNLOCK
SET ORDER TO TAG BYCODE
SET DELETED ON
DbSeek("ZETA")
Mark(out,"deleted hidden")
SET DELETED OFF
DbSeek("ZETA")
Mark(out,"deleted visible")
CLOSE DATABASES

USE ITEMS EXCLUSIVE
SET INDEX TO ITEMS,LOOKUP
REINDEX
PACK
FOR i := 1 TO 7
   SET ORDER TO (i)
   FWrite(out,OrdName(i)+Chr(13)+Chr(10))
   GO TOP
   DO WHILE ! Eof()
      FWrite(out,LTrim(Str(RecNo()))+" ")
      SKIP
   ENDDO
   FWrite(out,Chr(13)+Chr(10))
NEXT
FClose(out)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Mark(out,label)
FIELD CODE
FWrite(out,label+"|"+IIf(Found(),"T","F")+"|"+IIf(Eof(),"T","F")+"|"+LTrim(Str(RecNo()))+"|"+RTrim(CODE)+Chr(13)+Chr(10))
RETURN

STATIC PROCEDURE Fail(err)
LOCAL out := FCreate("ERROR.TXT")
FWrite(out,err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+err:Operation+"/"+err:Description+Chr(13)+Chr(10))
FWrite(out,ProcName(3)+"/"+LTrim(Str(ProcLine(3)))+Chr(13)+Chr(10))
FClose(out)
ErrorLevel(1)
QUIT
RETURN
