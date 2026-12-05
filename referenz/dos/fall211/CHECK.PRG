REQUEST DBFMDX

PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), i, key, probes
FIELD CODE, QTY, STAMP
ErrorBlock({|err| Done(err)})
SET DATE AMERICAN
SET EPOCH TO 1900
RddSetDefault("DBFMDX")
FWrite(out,IndexExt()+Chr(13)+Chr(10))
IF ! File("ITEMS.DBF")
   DbCreate("ITEMS",{{"CODE","C",8,0},{"QTY","N",8,2},{"STAMP","D",8,0}})
   USE ITEMS EXCLUSIVE
   FOR i := 1 TO 140
      APPEND BLANK
      REPLACE CODE WITH "X"+StrZero(141-i,3), QTY WITH i-50.5, STAMP WITH CToD("01/01/96")+i
   NEXT
   FOR i := 1 TO 4
      APPEND BLANK
      REPLACE CODE WITH {"ZETA","ALFA","ALFA","ALPINE"}[i], QTY WITH {-100,0,20,20}[i], STAMP WITH CToD("01/01/95")+i
   NEXT
   INDEX ON CODE TAG BYCODE
   INDEX ON QTY TAG BYQTY DESCENDING
   INDEX ON STAMP TAG BYDATE
   INDEX ON Upper(SubStr(CODE,1,1)) TAG BYINIT UNIQUE
   INDEX ON CODE+Space(96) TAG BYWIDE
   INDEX ON CODE TAG ACTIVE FOR QTY >= 0
   INDEX ON QTY TAG EXTQTY TO LOOKUP
   CLOSE DATABASES
ENDIF
USE ITEMS SHARED
FWrite(out,RddName()+"|"+OrdName(1)+"|"+OrdName(6)+"|"+ValType(OrdName(7))+"|"+OrdName()+Chr(13)+Chr(10))
FOR i := 1 TO 6
   SET ORDER TO (i)
   FWrite(out,LTrim(Str(IndexOrd()))+"|"+LTrim(Str(OrdNumber()))+"|"+OrdName()+"|"+IndexKey(i)+Chr(13)+Chr(10))
   GO TOP
   DO WHILE ! Eof()
      FWrite(out,LTrim(Str(RecNo()))+" ")
      SKIP
   ENDDO
   FWrite(out,Chr(13)+Chr(10))
   GO BOTTOM
   State(out,"BOTTOM")
NEXT
SET ORDER TO TAG BYCODE
probes := {"ALFA","AL","ALZ","X043","ZZZZ"}
FOR i := 1 TO Len(probes)
   key := probes[i]
   DbSeek(key)
   State(out,"exact "+key)
   DbSeek(key,.T.)
   State(out,"soft "+key)
NEXT
DbSeek("ALFA",.F.,.T.)
State(out,"last duplicate")
SET ORDER TO TAG BYQTY
probes := {-100,-100.00,-49.50,-1,0,20,20.00,89.50,250}
FOR i := 1 TO Len(probes)
   key := probes[i]
   DbSeek(key,.T.)
   State(out,"number "+LTrim(Str(key,8,2)))
NEXT
SET ORDER TO TAG BYDATE
DbSeek(CToD("01/03/95"))
State(out,"date")
SET ORDER TO TAG BYINIT
DbSeek("A")
State(out,"unique")
SET INDEX TO LOOKUP
FWrite(out,OrdName(1)+"|"+OrdName(2)+"|"+OrdName()+Chr(13)+Chr(10))
SET ORDER TO TAG EXTQTY
DbSeek(-100)
State(out,"external")
SET INDEX TO
FWrite(out,"clear|"+OrdName(1)+"|"+OrdName()+Chr(13)+Chr(10))
FClose(out)
ErrorLevel(7)
RETURN

STATIC PROCEDURE State(out,label)
FIELD CODE
FWrite(out,label+"|"+IIf(Found(),"T","F")+"|"+IIf(Eof(),"T","F")+"|"+LTrim(Str(RecNo()))+"|"+RTrim(CODE)+Chr(13)+Chr(10))
RETURN

STATIC PROCEDURE Done(err)
LOCAL f := FCreate("ERROR.TXT"), i, line
FWrite(f,err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+err:Operation+"/"+err:Description+Chr(13)+Chr(10))
FOR i := 2 TO 6
   line := LTrim(Str(ProcLine(i)))
   FWrite(f,ProcName(i)+"/"+line+Chr(13)+Chr(10))
NEXT
FClose(f)
ErrorLevel(1)
QUIT
RETURN
