PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), a, b, c, missing, m, noField, noWField, wa, saved := ErrorBlock({|err| Break(err)})
MEMVAR SHAREDVAR, SAME
PUBLIC SHAREDVAR := "public", SAME := "memvar"
Probe(h,"creation no current",{|| {ValType(FieldBlock("SAME")),ValType(FieldWBlock("SAME",1)),ValType(FieldWBlock("SAME")),ValType(FieldWBlock("SAME","ONE"))}})
noField := FieldBlock("SAME")
noWField := FieldWBlock("SAME",1)
DbCreate("ONE",{{"SAME","C",5,0},{"CNT","N",4,0}})
USE ONE ALIAS ONE EXCLUSIVE
APPEND BLANK
REPLACE SAME WITH "ONE", CNT WITH 12
wa := Select()
a := FieldBlock("same")
b := FieldWBlock("same",wa)
c := FieldWBlock("same",0)
missing := FieldBlock("MISSING")
m := MemVarBlock("sharedvar")
Probe(h,"creation open",{|| {ValType(a),ValType(b),ValType(c),ValType(missing),ValType(FieldWBlock("SAME",-1)),ValType(FieldWBlock("SAME",256)),ValType(FieldBlock(1)),ValType(FieldBlock()),ValType(FieldBlock(" SAME ")),ValType(FieldBlock("ONE->SAME"))}})
Probe(h,"created before opening",{|| {Eval(noField),Eval(noWField)}})
Probe(h,"first getters",{|| {Eval(a),Eval(b),Eval(m),Select()}})
Probe(h,"zero fixed area",{|| Eval(c)})
Probe(h,"missing field",{|| Eval(missing)})
Probe(h,"field padded name",{|| Eval(FieldBlock(" SAME "))})
Probe(h,"field qualified name",{|| Eval(FieldBlock("ONE->SAME"))})
Probe(h,"numeric block",{|| {Eval(FieldBlock("CNT"),42),Eval(FieldBlock("CNT"),NIL),Eval(FieldBlock("CNT"),75,99)}})
DbCreate("TWO",{{"SAME","C",7,0},{"CNT","N",5,0}})
USE TWO ALIAS TWO EXCLUSIVE NEW
APPEND BLANK
REPLACE SAME WITH "TWO", CNT WITH 34
Probe(h,"different current area",{|| {Eval(a),Eval(b),Select()}})
Probe(h,"field update",{|| {Eval(a,"SECOND-LONG"),Eval(b,"FIRST-LONG"),Eval(a),Eval(b),Select()}})
Probe(h,"field explicit nil",{|| {Eval(a,NIL),Eval(b,NIL),Select()}})
Probe(h,"typed field error",{|| Eval(b,99)})
Probe(h,"missing memory",{|| {ValType(MemVarBlock("MISSING")),ValType(MemVarBlock()),ValType(MemVarBlock(123)),ValType(MemVarBlock(" sharedvar ")),ValType(MemVarBlock("M->SHAREDVAR"))}})
Probe(h,"memory shadow",{|| Shadow(m)})
Probe(h,"memory after shadow",{|| {Eval(m),Eval(m,NIL),Eval(m)}})
Probe(h,"memory names",{|| {Eval(MemVarBlock("SAME")),Eval(FieldBlock("SAME"))}})
Probe(h,"retained memory",{|| Eval(MakePrivate())})
RELEASE SHAREDVAR
Probe(h,"released memory getter",{|| Eval(m)})
Probe(h,"released memory setter",{|| Eval(m,"AFTER")})
Probe(h,"released binding",{|| Eval(m)})
Emit(h,"binding visibility",Type("M->SHAREDVAR"))
ONE->(DbCloseArea())
Probe(h,"closed fixed area",{|| Eval(b)})
Probe(h,"closed fixed area set",{|| Eval(b,"CLOSED")})
SELECT (wa)
USE ONE ALIAS ONE EXCLUSIVE
Probe(h,"reopened fixed area",{|| {Eval(b),Select()}})
USE
DbCloseAll()
Probe(h,"no area by name",{|| Eval(a)})
ErrorBlock(saved)
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION Shadow(bBlock)
MEMVAR SHAREDVAR
PRIVATE SHAREDVAR := "private"
RETURN {Eval(bBlock),Eval(bBlock,"changed"),SHAREDVAR}

STATIC FUNCTION MakePrivate()
MEMVAR HOLDVAR
PRIVATE HOLDVAR := 17
RETURN MemVarBlock("HOLDVAR")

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
