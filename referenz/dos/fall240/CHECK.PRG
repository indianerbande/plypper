#include "ORD.CH"
REQUEST DBFNTX, DBFCDX

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), i, saved := ErrorBlock({|err| Break(err)})
DbCreate("ROOT",{{"CODE","N",4,0}},"DBFNTX")
DbCreate("TREE",{{"CODE","N",4,0},{"LABEL","C",4,0}},"DBFCDX")
USE TREE VIA "DBFCDX" ALIAS CHILD EXCLUSIVE NEW
FOR i := 1 TO 5
   APPEND BLANK
   REPLACE CODE WITH Int((i+1)/2), LABEL WITH Chr(64+i)
NEXT
INDEX ON FIELD->CODE TAG BYCODE
USE ROOT ALIAS PARENT EXCLUSIVE NEW
FOR i := 1 TO 4
   APPEND BLANK
   REPLACE CODE WITH i
NEXT
GO TOP
Probe(h,"relate scoped",{|| OrdSetRelation("CHILD",{||PARENT->CODE},"PARENT->CODE")})
Probe(h,"relation info",{|| {DbRelation(1), DbRSelect(1) == Select("CHILD")}})
FOR i := 1 TO 4
   GO i
   Emit(h,"child "+Ltrim(Str(i)),CHILD->(ChildData()))
NEXT
GO 99
Emit(h,"parent eof",CHILD->(ChildData()))
GO 2
CHILD->(OrdKeyCount())
DbClearRelation()
Emit(h,"clear scope",CHILD->(ChildData()))
GO TOP
Probe(h,"relate plain",{|| DbSetRelation(Select("CHILD"),{||PARENT->CODE},"PARENT->CODE")})
Emit(h,"plain",CHILD->(ChildData()))
DbClearRelation()
SET RELATION TO PARENT->CODE INTO CHILD SCOPED
Emit(h,"scoped command",CHILD->(ChildData()))
DbCloseAll()
ErrorBlock(saved)
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION ChildData()
LOCAL a := {RecNo(), EOF(), OrdScope(0), OrdScope(1), OrdKeyCount()}
GO TOP
DO WHILE !Eof()
   AAdd(a,RTrim(FIELD->LABEL))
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
