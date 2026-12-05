#include "ORD.CH"
REQUEST DBFNTX, DBFCDX

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), f, saved := ErrorBlock({|err| Break(err)})
DbCreate("FOX",{{"CODE","N",7,2},{"NAME","C",8,0}},"DBFCDX")
USE FOX VIA "DBFCDX" EXCLUSIVE
Probe(h,"cdx missing", {|| {DbOrderInfo(DBOI_FILEHANDLE),DbOrderInfo(DBOI_FULLPATH),DbOrderInfo(DBOI_KEYTYPE)}})
APPEND BLANK
REPLACE CODE WITH 2.25, NAME WITH "ZETA"
INDEX ON FIELD->NAME TAG BYNAME
INDEX ON FIELD->CODE TAG BYCODE
f := DbOrderInfo(DBOI_FILEHANDLE)
Probe(h,"cdx shared bag", {|| {f >= 5, f == DbOrderInfo(DBOI_FILEHANDLE,NIL,"BYNAME"), CheckHandle(f), DbOrderInfo(DBOI_FILEHANDLE,NIL,"MISSING")}})
MakeDir("SUB")
INDEX ON FIELD->CODE TAG EXTERNAL TO SUB\SIDE
Probe(h,"cdx different bag", {|| {DbOrderInfo(DBOI_FILEHANDLE) >= 5, DbOrderInfo(DBOI_FILEHANDLE) <> f, DbOrderInfo(DBOI_FULLPATH), DbOrderInfo(DBOI_FULLPATH,NIL,"BYCODE")}})
USE
Probe(h,"cdx closed", {|| {Len(FReadStr(f,1)), FError()}})
DbCreate("ROOT",{{"CODE","N",7,2},{"NAME","C",8,0}},"DBFNTX")
USE ROOT EXCLUSIVE
Probe(h,"ntx missing", {|| {DbOrderInfo(DBOI_FILEHANDLE),DbOrderInfo(DBOI_FULLPATH),DbOrderInfo(DBOI_KEYTYPE)}})
APPEND BLANK
REPLACE CODE WITH 2.25, NAME WITH "ZETA"
INDEX ON FIELD->CODE TO BYCODE
INDEX ON FIELD->NAME TO BYNAME
SET INDEX TO BYCODE,BYNAME
SET ORDER TO 1
f := DbOrderInfo(DBOI_FILEHANDLE)
Probe(h,"ntx separate", {|| {f >= 5, f <> DbOrderInfo(DBOI_FILEHANDLE,NIL,"BYNAME"), DbOrderInfo(DBOI_FILEHANDLE, "BYNAME") == f, CheckHandle(f), DbOrderInfo(DBOI_FILEHANDLE,NIL,"MISSING") == f}})
Probe(h,"ntx descending", {|| {DbOrderInfo(DBOI_ISDESC,NIL,NIL,.T.),DbOrderInfo(DBOI_ISDESC),DbOrderInfo(DBOI_POSITION)}})
SET INDEX TO
Probe(h,"ntx detached", {|| {Len(FReadStr(f,1)), FError()}})
USE
ErrorBlock(saved)
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION CheckHandle(f)
LOCAL buf := Space(2), same := DbOrderInfo(DBOI_FILEHANDLE) == f, n
FSeek(f,0)
n := FRead(f,@buf,2)
RETURN {same,n,FSeek(f,0,1),FError(),IIf(n==2,Asc(buf),0),IIf(n==2,Asc(SubStr(buf,2)),0)}

STATIC PROCEDURE Probe(out,label,block)
LOCAL err, value
BEGIN SEQUENCE
   value := Eval(block)
   Emit(out,label,value)
RECOVER USING err
   Emit(out,label,"ERROR/"+err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+err:Operation+"/"+LTrim(Str(err:GenCode))+"/"+IIf(err:CanDefault,"D","-")+IIf(err:CanRetry,"R","-")+IIf(err:CanSubstitute,"S","-"))
END SEQUENCE
RETURN
STATIC PROCEDURE Emit(out,label,value)
FWrite(out,label+"|"+Describe(value)+Chr(13)+Chr(10))
RETURN
STATIC FUNCTION Describe(value)
LOCAL kind := ValType(value), result := "", n
DO CASE
CASE kind == "C"
   result := value
CASE kind == "N"
   result := LTrim(Str(value,20,2))
CASE kind == "A"
   FOR n := 1 TO Len(value)
      result += "{"+Describe(value[n])+"}"
   NEXT
CASE kind == "D"
   result := DToS(value)
CASE kind == "L"
   result := IIf(value,"T","F")
ENDCASE
RETURN kind+"/"+result
