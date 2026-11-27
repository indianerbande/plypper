PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), o, old := ErrorBlock({|e| Report(h, e)})
LOCAL cClass, oBase
cClass := ReadBase()
oBase := cClass:New()
o := ReadChild():New()
Emit(h, "initial", o:nLeft + o:nRight + o:ProtectedValue())
Emit(h, "base updates", o:UpdateBase())
Emit(h, "subclass reads protected", o:ReadProtected())
Emit(h, "subclass updates exported", o:UpdateExported())
Try(h, "external assignment", {|| o:nLeft := 81})
Try(h, "external compound assignment", {|| o:nRight += 5})
Try(h, "subclass assignment to protected", {|| o:UpdateProtected()})
Emit(h, "after rejected writes", o:nLeft + o:nRight + o:ProtectedValue())
Emit(h, "class field initial", cClass:nTotal)
Try(h, "external class assignment", {|| cClass:nTotal := 91})
Emit(h, "class field after rejected write", cClass:nTotal)
Try(h, "owner writes hidden", {|| oBase:SetHidden()})
ErrorBlock({|e| Note(h, e)})
Emit(h, "returning handler", (o:nLeft := 123))
Emit(h, "value after return", o:nLeft)
ErrorBlock(old)
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Try(h, cLabel, b)
BEGIN SEQUENCE
    Emit(h, cLabel, Eval(b))
RECOVER
    Emit(h, cLabel, "rejected")
END SEQUENCE
RETURN

STATIC PROCEDURE Report(h, e)
Emit(h, "diagnostic", e:Operation + "|" + e:Description + "|" + e:Subsystem + "|" + ;
    LTrim(Str(e:GenCode)) + "|" + LTrim(Str(e:SubCode)) + "|" + LTrim(Str(e:Severity)) + "|" + ;
    IIf(e:CanSubstitute,"S","-") + IIf(e:CanDefault,"D","-") + IIf(e:CanRetry,"R","-") + "|" + ValType(e:Args))
BREAK
RETURN

STATIC FUNCTION Note(h, e)
Emit(h, "note", e:Operation)
RETURN .F.

STATIC PROCEDURE Emit(h, cLabel, x)
IF ValType(x) == "N"
    x := LTrim(Str(x))
ELSEIF ValType(x) == "U"
    x := "NIL"
ENDIF
FWrite(h, cLabel + "=" + x + Chr(13) + Chr(10))
RETURN
