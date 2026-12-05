#include "ORD.CH"
REQUEST DBFNTX, DBFCDX

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), n, saved := ErrorBlock({|err| Break(err)})
DbCreate("FOX",{{"CODE","N",7,2},{"NAME","C",8,0}},"DBFCDX")
USE FOX VIA "DBFCDX" EXCLUSIVE
APPEND BLANK
REPLACE CODE WITH 2.25, NAME WITH "ZETA"
APPEND BLANK
REPLACE CODE WITH 1, NAME WITH "ALPHA"
APPEND BLANK
REPLACE CODE WITH 3.5, NAME WITH "BETA"
APPEND BLANK
REPLACE CODE WITH 2.25, NAME WITH "ALPHA"
INDEX ON FIELD->NAME TAG BYNAME
INDEX ON FIELD->CODE TAG BYCODE
SET ORDER TO TAG BYCODE
GO TOP
Probe(h,"custom set", {|| {DbOrderInfo(DBOI_CUSTOM,NIL,NIL,.T.),DbOrderInfo(DBOI_CUSTOM),DbOrderInfo(DBOI_KEYCOUNT)}})
Probe(h,"custom delete", {|| {DbOrderInfo(DBOI_KEYDELETE,"FOX","BYCODE",1), DbOrderInfo(DBOI_KEYCOUNT)}})
Probe(h,"custom add", {|| {DbOrderInfo(DBOI_KEYADD,"FOX","BYCODE",5), DbOrderInfo(DBOI_KEYCOUNT)}})
APPEND BLANK
REPLACE CODE WITH 7
Probe(h,"custom after append", {|| {DbOrderInfo(DBOI_CUSTOM),DbOrderInfo(DBOI_KEYCOUNT)}})
USE
USE FOX VIA "DBFCDX" EXCLUSIVE
SET ORDER TO TAG BYCODE
Probe(h,"custom reopened", {|| {DbOrderInfo(DBOI_CUSTOM),DbOrderInfo(DBOI_KEYCOUNT)}})
GO TOP
Probe(h,"custom first key", {|| {DbOrderInfo(DBOI_KEYVAL),RecNo()}})
GO BOTTOM
Probe(h,"custom last key", {|| {DbOrderInfo(DBOI_KEYVAL),RecNo()}})
DELETE
PACK
Probe(h,"custom packed", {|| {DbOrderInfo(DBOI_CUSTOM),DbOrderInfo(DBOI_KEYCOUNT)}})
REINDEX
Probe(h,"custom reindexed", {|| {DbOrderInfo(DBOI_CUSTOM),DbOrderInfo(DBOI_KEYCOUNT)}})
Probe(h,"custom unset",{|| {DbOrderInfo(DBOI_CUSTOM,NIL,NIL,.F.),DbOrderInfo(DBOI_CUSTOM)}})
Probe(h,"custom restore",{|| {DbOrderInfo(DBOI_CUSTOM,NIL,NIL,.T.),DbOrderInfo(DBOI_CUSTOM)}})
USE
ErrorBlock(saved)
FClose(h)
ErrorLevel(7)
RETURN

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
