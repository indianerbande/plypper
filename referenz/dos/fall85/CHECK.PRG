PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), o, bare, plain
plain := InitBase():New(3)
Emit(h, "implicit root call", plain:State())
bare := InitEmpty():New()
Emit(h, "empty argument list", bare:State())
o := InitChild():New(7)
Emit(h, "arguments and call order", o:State())
Emit(h, "named superclass method", o:Reset(6))
Emit(h, "state after named call", o:State())
Emit(h, "independent base object", plain:State())
bare := InitChild():BasicNew()
Emit(h, "basicnew value type", ValType(bare:cTrace))
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h, cLabel, cValue)
FWrite(h, cLabel + "=" + cValue + Chr(13) + Chr(10))
RETURN
