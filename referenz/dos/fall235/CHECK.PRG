#include "ORD.CH"
REQUEST DBFNTX, DBFCDX

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), n, saved := ErrorBlock({|err| Break(err)})
SET CENTURY ON
DbCreate("FOX",{{"CODE","N",7,2},{"NAME","C",8,0},{"PAID","L",1,0},{"DAY","D",8,0}},"DBFCDX")
USE FOX VIA "DBFCDX" EXCLUSIVE
APPEND BLANK
REPLACE CODE WITH 2.25, NAME WITH "ZETA"
APPEND BLANK
REPLACE CODE WITH 1, NAME WITH "ALPHA", PAID WITH .T., DAY WITH CToD("12/05/2026")
APPEND BLANK
REPLACE CODE WITH 3.5, NAME WITH "BETA"
APPEND BLANK
REPLACE CODE WITH 2.25, NAME WITH "ALPHA"
INDEX ON FIELD->NAME TAG BYNAME
INDEX ON FIELD->CODE TAG BYCODE
SET ORDER TO TAG BYCODE
GO TOP
Probe(h,"cdx type size", {|| {DbOrderInfo(DBOI_KEYTYPE),DbOrderInfo(DBOI_KEYSIZE),DbOrderInfo(DBOI_KEYTYPE,NIL,"BYNAME"),DbOrderInfo(DBOI_KEYSIZE,NIL,"BYNAME"),DbOrderInfo(DBOI_KEYTYPE,NIL,"MISSING"), DbOrderInfo(DBOI_KEYVAL,NIL,"BYNAME")}})
Probe(h,"cdx change direction", {|| {DbOrderInfo(DBOI_ISDESC,NIL,NIL,.T.),DbOrderInfo(DBOI_ISDESC),RecNo(), DbOrderInfo(DBOI_POSITION)}})
GO TOP
Probe(h,"cdx desc top", {|| {RecNo(),DbOrderInfo(DBOI_KEYVAL),DbOrderInfo(DBOI_KEYNORAW)}})
Probe(h,"cdx desc restore",{|| {DbOrderInfo(DBOI_ISDESC,NIL,NIL,.F.),DbOrderInfo(DBOI_ISDESC)}})
GO TOP
Probe(h,"cdx move valid",{|| {DbOrderInfo(DBOI_POSITION,NIL,NIL,3),RecNo(),DbOrderInfo(DBOI_POSITION)}})
Probe(h,"cdx move invalid",{|| {DbOrderInfo(DBOI_POSITION,NIL,NIL,99),RecNo(),DbOrderInfo(DBOI_POSITION),EOF()}})
GO TOP
Probe(h,"cdx named scope",{|| {DbOrderInfo(DBOI_SCOPETOP,NIL,"BYNAME","B"), DbOrderInfo(DBOI_SCOPETOP), ;
                               DbOrderInfo(DBOI_SCOPETOP,NIL,"BYNAME"),DbOrderInfo(DBOI_KEYCOUNT,NIL,"BYNAME"), ;
                               DbOrderInfo(DBOI_KEYNORAW,NIL,"BYNAME")}})
Probe(h,"cdx clear named scope",{|| DbOrderInfo(DBOI_SCOPETOPCLEAR,NIL,"BYNAME")})
Probe(h,"cdx set scopes", {|| {DbOrderInfo(DBOI_SCOPETOP,NIL,NIL,2.25),DbOrderInfo(DBOI_SCOPEBOTTOM,NIL,NIL,3),DbOrderInfo(DBOI_SCOPETOP),DbOrderInfo(DBOI_SCOPEBOTTOM),OrdScope(0),OrdScope(1)}})
GO TOP
Probe(h,"cdx scoped top", {|| {RecNo(),DbOrderInfo(DBOI_POSITION),DbOrderInfo(DBOI_KEYCOUNT),DbOrderInfo(DBOI_KEYVAL),DbOrderInfo(DBOI_KEYNORAW),DbOrderInfo(DBOI_KEYCOUNTRAW)}})
SET FILTER TO RTrim(FIELD->NAME) == "ALPHA"
GO TOP
Probe(h,"cdx scoped filtered", {|| {RecNo(),DbOrderInfo(DBOI_POSITION),DbOrderInfo(DBOI_KEYCOUNT),DbOrderInfo(DBOI_KEYVAL),DbOrderInfo(DBOI_KEYNORAW),DbOrderInfo(DBOI_KEYCOUNTRAW)}})
SET FILTER TO
Probe(h,"cdx clear top bottom",{|| {DbOrderInfo(DBOI_SCOPETOPCLEAR),DbOrderInfo(DBOI_SCOPEBOTTOMCLEAR),OrdScope(0),OrdScope(1)}})
GO TOP
Probe(h,"cdx unique forward",{|| {DbOrderInfo(DBOI_SKIPUNIQUE,NIL,NIL,1),RecNo(),DbOrderInfo(DBOI_KEYVAL),DbOrderInfo(DBOI_SKIPUNIQUE,NIL,NIL,1),RecNo(),DbOrderInfo(DBOI_KEYVAL),DbOrderInfo(DBOI_SKIPUNIQUE,NIL,NIL,1),RecNo(),EOF()}})
Probe(h,"cdx unique back",{|| {DbOrderInfo(DBOI_SKIPUNIQUE,NIL,NIL,-1),RecNo(),DbOrderInfo(DBOI_KEYVAL),DbOrderInfo(DBOI_SKIPUNIQUE,NIL,NIL,-1),RecNo(),DbOrderInfo(DBOI_KEYVAL)}})
GO TOP
Probe(h,"cdx skip direction only",{|| {DbOrderInfo(DBOI_SKIPUNIQUE,NIL,NIL,2),RecNo(), DbOrderInfo(DBOI_SKIPUNIQUE,NIL,NIL,-2),RecNo()}})
SET FILTER TO FIELD->CODE > 1
GO TOP
Probe(h,"cdx optimized filter",{|| {DbOrderInfo(DBOI_POSITION),DbOrderInfo(DBOI_KEYCOUNT),DbOrderInfo(DBOI_KEYNORAW),DbOrderInfo(DBOI_KEYCOUNTRAW),DbOrderInfo(DBOI_OPTLEVEL)}})
SET FILTER TO FIELD->CODE > 1 .AND. Len(AllTrim(FIELD->NAME)) > 1
Probe(h,"cdx partly optimized",{|| DbOrderInfo(DBOI_OPTLEVEL)})
SET FILTER TO
GO 1
DELETE
SET DELETED ON
GO 4
Probe(h,"cdx deleted record",{|| {DbOrderInfo(DBOI_POSITION),DbOrderInfo(DBOI_KEYCOUNT), ;
                                  DbOrderInfo(DBOI_KEYNORAW),DbOrderInfo(DBOI_KEYCOUNTRAW)}})
GO 1
RECALL
SET DELETED OFF
INDEX ON FIELD->CODE TAG TEMP FOR FIELD->CODE > 1 EVAL KeyProgress(h) EVERY 1
INDEX ON FIELD->CODE TAG EVERY2 FOR FIELD->CODE > 1 EVAL KeyProgress(h) EVERY 2
Probe(h,"keys included afterward",{|| DbOrderInfo(DBOI_KEYSINCLUDED)})
Probe(h,"cdx set settings",{|| {DbOrderInfo(DBOI_STRICTREAD,NIL,NIL,.T.),DbOrderInfo(DBOI_STRICTREAD),DbOrderInfo(DBOI_OPTIMIZE,NIL,NIL,.T.),DbOrderInfo(DBOI_OPTIMIZE),DbOrderInfo(DBOI_AUTOOPEN,NIL,NIL,.T.),DbOrderInfo(DBOI_AUTOOPEN),DbOrderInfo(DBOI_AUTOORDER,NIL,NIL,2),DbOrderInfo(DBOI_AUTOORDER),DbOrderInfo(DBOI_AUTOSHARE,NIL,NIL,2),DbOrderInfo(DBOI_AUTOSHARE)}})
Probe(h,"cdx unsupported metadata",{|| {DbOrderInfo(DBOI_KEYDEC),DbOrderInfo(DBOI_HPLOCKING),DbOrderInfo(DBOI_LOCKOFFSET)}})
Probe(h,"cdx set codeblock",{|| {DbOrderInfo(DBOI_SETCODEBLOCK,NIL,NIL,{|| 12}), DbOrderInfo(DBOI_KEYVAL),DbOrderInfo(DBOI_KEYSIZE)}})
INDEX ON FIELD->PAID TAG BYPAID
GO 2
Probe(h,"cdx logical key",{|| {DbOrderInfo(DBOI_KEYTYPE),DbOrderInfo(DBOI_KEYSIZE),DbOrderInfo(DBOI_KEYVAL)}})
INDEX ON FIELD->DAY TAG BYDAY
GO 2
Probe(h,"cdx date key",{|| {DbOrderInfo(DBOI_KEYTYPE),DbOrderInfo(DBOI_KEYSIZE),DbOrderInfo(DBOI_KEYVAL)}})
USE
ErrorBlock(saved)
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION KeyProgress(h)
Emit(h,"keys included", {RecNo(), DbOrderInfo(DBOI_KEYSINCLUDED)})
RETURN .T.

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
