REQUEST DBFNTX
PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), n, saved := ErrorBlock({|err| Break(err)})
LOCAL fields := {{"CODE","N",3,0},{"NAME","C",8,0}}
DbCreate("ROOT",fields,"DBFNTX")
DbCreate("FIRST",fields,"DBFNTX")
DbCreate("SECOND",fields,"DBFNTX")
USE ROOT ALIAS PARENT NEW
APPEND BLANK
REPLACE CODE WITH 2
APPEND BLANK
REPLACE CODE WITH 1
USE FIRST ALIAS CHILD1 NEW
APPEND BLANK
REPLACE NAME WITH "first 1"
APPEND BLANK
REPLACE NAME WITH "first 2"
USE SECOND ALIAS CHILD2 NEW
APPEND BLANK
REPLACE CODE WITH 2, NAME WITH "second 2"
APPEND BLANK
REPLACE CODE WITH 1, NAME WITH "second 1"
INDEX ON FIELD->CODE TO SECOND
SELECT PARENT
GO TOP
Probe(h,"invalid relation without code",{||{DbRelation(),DbRSelect()}})
Probe(h,"invalid relation with string",{||{DbRelation("1"),DbRSelect("1")}})
SET RELATION TO FIELD->CODE INTO CHILD1
SET RELATION ADDITIVE TO FIELD->CODE INTO CHILD2
FOR n:=-1 TO 3
   Probe(h,"relation index "+Str(n,2),{||{DbRelation(n),DbRSelect(n),Alias(DbRSelect(n))}})
NEXT
Probe(h,"relation count",{||DbInfo(22)})
Probe(h,"with decimals",{||{DbRelation(2.9),DbRSelect(2.9)}})
Probe(h,"at first parent",{||{CHILD1->(RecNo()),CHILD2->(RecNo()),CHILD1->NAME,CHILD2->NAME}})
SKIP
SELECT CHILD1
Probe(h,"aliased relation",{||{PARENT->(DbRelation(2)),PARENT->(DbRSelect(2)),PARENT->(DbInfo(22)),DbInfo(22),Select()}})
Probe(h,"at next parent",{||{CHILD1->(RecNo()),CHILD2->(RecNo()),CHILD1->NAME,CHILD2->NAME}})
SELECT CHILD1
USE
SELECT PARENT
Probe(h,"remove when child closes",{||{DbInfo(22),DbRelation(1),DbRSelect(1),DbRelation(2),DbRSelect(2)}})
SET RELATION TO
Probe(h,"clear",{||{DbInfo(22),DbRelation(1),DbRSelect(1)}})
DbSetRelation("CHILD2",{||FIELD->CODE},"custom display")
Probe(h,"explicit expression",{||{DbRelation(1),DbRSelect(1),DbInfo(22)}})
SET RELATION TO FIELD -> CODE  +  0 INTO CHILD2
Probe(h,"relation source spacing",{||{DbRelation(1),DbRSelect(1)}})
SET FILTER TO FIELD -> CODE>=0 .AND. (CODE+1)>0
Probe(h,"filter source spacing",{||DbInfo(28)})
Probe(h,"aliased field info",{||{PARENT->(DbFieldInfo(1,1)),CHILD2->(DbFieldInfo(3,2))}})
CLOSE DATABASES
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
