#include "ORD.CH"
REQUEST DBFNTX, DBFCDX

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), i, saved := ErrorBlock({|err| Break(err)})
Probe(h,"cond closed",{|| OrdCondSet()})
DbCreate("FOX",{{"CODE","N",5,0},{"NAME","C",5,0}},"DBFCDX")
USE FOX VIA "DBFCDX" EXCLUSIVE
FOR i := 1 TO 5
   APPEND BLANK
   REPLACE CODE WITH i, NAME WITH Chr(70-i)
NEXT
Probe(h,"cond scoped",{|| OrdCondSet("FIELD->CODE>2",{||FIELD->CODE>2},NIL,NIL,NIL,NIL,2,3)})
Probe(h,"create scoped",{|| OrdCreate(NIL,"BYCODE","FIELD->CODE",{||FIELD->CODE})})
Emit(h,"keys scoped",Keys())
Probe(h,"create full",{|| OrdCreate(NIL,"BYNAME","FIELD->NAME",{||FIELD->NAME})})
Emit(h,"keys full",Keys())
Probe(h,"cond custom",{|| OrdCondSet(NIL,NIL,NIL,NIL,NIL,NIL,NIL,NIL,NIL,NIL,NIL,.T.,NIL,.T.,NIL)})
OrdCreate("SIDE","CUSTOM","FIELD->CODE",{||FIELD->CODE})
Emit(h,"custom empty",{OrdSetFocus(),DbOrderInfo(DBOI_CUSTOM),OrdKeyCount(),DbOrderInfo(DBOI_ORDERCOUNT)})
GO 3
DbOrderInfo(DBOI_CUSTOM,NIL,NIL,.T.)
Probe(h,"custom explicit",{|| {OrdKeyAdd("CUSTOM","SIDE",60),OrdKeyCount(),OrdKeyAdd("CUSTOM","SIDE",70),OrdKeyCount()}})
Emit(h,"custom keys",Keys())
GO 3
Probe(h,"custom delete",{|| {OrdKeyDel("CUSTOM","SIDE",60),OrdKeyCount()}})
Emit(h,"custom remaining",Keys())
OrdCreate("SIDE","EXTRA","FIELD->NAME",{||FIELD->NAME})
Probe(h,"external before clear",{|| {OrdSetFocus(),DbOrderInfo(DBOI_ORDERCOUNT),RecNo()}})
OrdListClear()
Emit(h,"clear structural",{OrdSetFocus(),DbOrderInfo(DBOI_ORDERCOUNT), RecNo()})
GO 4
OrdListAdd("SIDE","EXTRA")
Emit(h,"add side one",{OrdSetFocus(),DbOrderInfo(DBOI_ORDERCOUNT),OrdName(3),OrdName(4),RecNo()})
USE
ErrorBlock(saved)
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION Keys()
LOCAL a := {}
GO TOP
DO WHILE !Eof()
   AAdd(a,OrdKeyVal())
   SKIP
ENDDO
RETURN a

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
