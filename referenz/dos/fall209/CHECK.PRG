REQUEST DBFNDX

PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), key, i, probes
SET DATE AMERICAN
SET EPOCH TO 1900
RddSetDefault("DBFNDX")
FWrite(out,IndexExt()+Chr(13)+Chr(10))
IF ! File("ITEMS.DBF")
   DbCreate("ITEMS",{{"CODE","C",8,0},{"QTY","N",8,2},{"STAMP","D",8,0}})
   USE ITEMS EXCLUSIVE
   FOR i := 1 TO 120
      APPEND BLANK
      REPLACE CODE WITH "X"+StrZero(121-i,3), QTY WITH i-50.5, STAMP WITH CToD("01/01/96")+i
   NEXT
   FOR i := 1 TO 4
      APPEND BLANK
      REPLACE CODE WITH {"ZETA","ALFA","ALFA","ALPINE"}[i], QTY WITH {-100,0,20,20}[i], STAMP WITH CToD("01/01/95")+i
   NEXT
   INDEX ON CODE TO BYCODE
   INDEX ON QTY TO BYQTY
   INDEX ON STAMP TO BYDATE
   INDEX ON Upper(SubStr(CODE,1,1)) TO BYINIT UNIQUE
   INDEX ON CODE+Space(192) TO BYWIDE
   CLOSE DATABASES
ENDIF
USE ITEMS SHARED
SET INDEX TO BYCODE,BYQTY,BYDATE,BYINIT,BYWIDE
FWrite(out,RddName()+"|"+IndexExt()+"|"+OrdName(1)+Chr(13)+Chr(10))
FOR i := 1 TO 5
   SET ORDER TO (i)
   FWrite(out,LTrim(Str(IndexOrd()))+"|"+IndexKey(i)+Chr(13)+Chr(10))
   GO TOP
   DO WHILE ! Eof()
      FWrite(out,LTrim(Str(RecNo()))+" ")
      SKIP
   ENDDO
   FWrite(out,Chr(13)+Chr(10))
   GO BOTTOM
   State(out,"BOTTOM")
NEXT
SET ORDER TO 1
probes := {"ALFA","AL","ALZ","X043","ZZZZ"}
FOR i := 1 TO Len(probes)
   key := probes[i]
   DbSeek(key)
   State(out,"exact "+key)
   DbSeek(key,.T.)
   State(out,"soft "+key)
NEXT
SET ORDER TO 2
probes := {-100,-1,0,20,250}
FOR i := 1 TO Len(probes)
   key := probes[i]
   DbSeek(key,.T.)
   State(out,"number "+LTrim(Str(key)))
NEXT
SET ORDER TO 3
DbSeek(CToD("01/03/95"))
State(out,"date")
SET ORDER TO 4
DbSeek("A")
State(out,"unique")
SET ORDER TO 1
FWrite(out,ValType(OrdDescend())+"|"+IIf(OrdDescend(,,.T.),"T","F")+"|"+ValType(OrdDescend())+Chr(13)+Chr(10))
GO TOP
State(out,"ndx order")
FClose(out)
ErrorLevel(7)
RETURN

STATIC PROCEDURE State(out,label)
FWrite(out,label+"|"+IIf(Found(),"T","F")+"|"+IIf(Eof(),"T","F")+"|"+LTrim(Str(RecNo()))+"|"+RTrim(CODE)+Chr(13)+Chr(10))
RETURN
