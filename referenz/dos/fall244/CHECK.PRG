PROCEDURE Main()
FIELD KNOWN
LOCAL h := FCreate("RESULT.TXT"), a, stale, wa, saved := ErrorBlock({|err| Break(err)})
MEMVAR MEMONLY
PUBLIC MEMONLY := "public"
Probe(h,"preloaded symbols",{|| {ValType(FieldBlock("KNOWN")),ValType(FieldBlock("COLONLY")),ValType(FieldBlock("MEMONLY")),ValType(FieldBlock("ALTNAME")),ValType(FieldBlock("FIELDGET"))}})
a := FieldBlock("KNOWN")
DbCreate("TEST",{{"COLONLY","N",5,0},{"KNOWN","C",4,0}})
Probe(h,"created file",{|| ValType(FieldBlock("COLONLY"))})
USE TEST ALIAS TEST EXCLUSIVE
APPEND BLANK
REPLACE KNOWN WITH "CODE"
wa := Select()
Probe(h,"open file",{|| {ValType(FieldBlock("COLONLY")),Eval(a),ValType(FieldBlock("KNOWN ")),ValType(FieldBlock("known")),ValType(MemVarBlock("MEMONLY ")),ValType(MemVarBlock("memonly"))}})
Probe(h,"no matching field",{|| Eval(FieldBlock("MEMONLY"))})
Probe(h,"fractional area",{|| Eval(FieldWBlock("KNOWN",wa+0.9))})
Probe(h,"16 bit area",{|| Eval(FieldWBlock("KNOWN",65536+wa))})
Probe(h,"negative area evaluation",{|| Eval(FieldWBlock("KNOWN",-1))})
Probe(h,"too high area evaluation",{|| Eval(FieldWBlock("KNOWN",256))})
stale := FieldWBlock("KNOWN",wa)
USE
Probe(h,"symbol after close",{|| {ValType(FieldBlock("COLONLY")),ValType(FieldWBlock("COLONLY",wa))}})
DbCreate("NEXT",{{"KNOWN","C",8,0},{"COLONLY","N",4,0}})
USE NEXT ALIAS NEXT EXCLUSIVE
APPEND BLANK
REPLACE KNOWN WITH "NEW"
Probe(h,"reused slot",{|| {Eval(stale),Select(),Eval(stale,"LONGER NAME"),Eval(stale)}})
USE
IF .F.
   EVAL({||FIELD->ALTNAME})
ENDIF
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
