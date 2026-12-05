REQUEST DBFNDX

PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), i, previous, failure
SET DATE AMERICAN
SET EPOCH TO 1900
RddSetDefault("DBFNDX")
USE ITEMS SHARED
SET INDEX TO BYCODE,BYQTY,BYDATE,BYINIT,BYWIDE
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
APPEND BLANK
REPLACE CODE WITH "YPSILON", QTY WITH -51.25, STAMP WITH CToD("01/01/95")
COMMIT
UNLOCK
GO 121
IF ! RLock()
   ErrorLevel(2)
   RETURN
ENDIF
DELETE
COMMIT
UNLOCK
SET DELETED ON
DbSeek("ZETA")
Mark(out,"deleted hidden")
SET DELETED OFF
DbSeek("ZETA")
Mark(out,"deleted visible")
CLOSE DATABASES

USE ITEMS EXCLUSIVE
previous := ErrorBlock({|err| Break(err)})
BEGIN SEQUENCE
   INDEX ON CODE TO DESCEND DESCENDING
RECOVER USING failure
   FWrite(out,failure:SubSystem+"/"+LTrim(Str(failure:SubCode))+"/"+LTrim(Str(failure:GenCode))+"/"+failure:Description+Chr(13)+Chr(10))
END SEQUENCE
ErrorBlock(previous)
SET INDEX TO BYCODE,BYQTY,BYDATE,BYINIT,BYWIDE
REINDEX
PACK
FOR i := 1 TO 5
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
FWrite(out,label+"|"+IIf(Found(),"T","F")+"|"+IIf(Eof(),"T","F")+"|"+LTrim(Str(RecNo()))+"|"+RTrim(CODE)+Chr(13)+Chr(10))
RETURN
