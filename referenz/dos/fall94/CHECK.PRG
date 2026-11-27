#include "CLASS(Y).CH"

PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), o := Sichtbar():New(), old

Emit(h, "first", At("ab", "zabab"))
Emit(h, "case", At("AB", "zabab"))
Emit(h, "empty target", At("a", ""))
Emit(h, "empty search", At("", "abc"))
Emit(h, "both empty", At("", ""))
Emit(h, "CP437 position", At(Chr(132) + "b", "a" + Chr(132) + "bc"))
SET EXACT OFF
Emit(h, "exact off", At("ab ", "ab ab"))
SET EXACT ON
Emit(h, "exact on", At("ab ", "ab ab"))
Emit(h, "binary zero", At(Chr(0) + "b", "a" + Chr(0) + "bc"))
old := ErrorBlock({|e| Capture(h, e)})
Emit(h, "nil target", At("a", NIL))
Emit(h, "wrong type", At(3, "abc"))
Emit(h, "replace all", StrTran("ab ab ab", "ab", "x"))
Emit(h, "delete", StrTran("ab ab ab", "ab"))
Emit(h, "from second", StrTran("ab ab ab", "ab", "x", 2))
Emit(h, "one from second", StrTran("ab ab ab", "ab", "x", 2, 1))
Emit(h, "overlap", StrTran("aaaaa", "aa", "a"))
Emit(h, "out of range", StrTran("ab ab", "ab", "x", 5))
Emit(h, "zero start", StrTran("ab ab", "ab", "x", 0))
Emit(h, "negative start", StrTran("ab ab", "ab", "x", -1))
Emit(h, "zero count", StrTran("ab ab", "ab", "x", 1, 0))
Emit(h, "negative count", StrTran("ab ab", "ab", "x", 1, -1))
Emit(h, "empty needle", StrTran("abc", "", "x"))
Emit(h, "empty source", StrTran("", "abc", "x"))
Emit(h, "binary replace", StrTran("a" + Chr(0) + "bc", Chr(0) + "b", Chr(132)))
Emit(h, "fractional range", StrTran("aa aa aa", "aa", "x", 1.8, 1.9))
Emit(h, "optional nil", StrTran("ab ab", "ab", NIL, NIL, NIL))
Emit(h, "optional wrong types", StrTran("ab ab", "ab", 3, "?", "?"))
Emit(h, "without needle", StrTran("abc"))
Emit(h, "wrong source", StrTran(123, "a"))
ErrorBlock(old)

Emit(h, "timer initial", WaitPeriod())
Emit(h, "timer start", WaitPeriod(50))
Emit(h, "timer active", WaitPeriod())
DO WHILE WaitPeriod()
ENDDO
Emit(h, "timer elapsed", WaitPeriod())
Emit(h, "timer reset", WaitPeriod(25))
Emit(h, "timer zero", WaitPeriod(0))
Emit(h, "timer after zero", WaitPeriod())
Emit(h, "timer negative", WaitPeriod(-2))
Emit(h, "timer after negative", WaitPeriod())
Emit(h, "timer wrong type", WaitPeriod("abc"))
WaitPeriod(50)
Emit(h, "timer active wrong type", WaitPeriod("abc"))
Emit(h, "timer active nil", WaitPeriod(NIL))
Emit(h, "timer active after wrong type", WaitPeriod())
Emit(h, "timer above one day", WaitPeriod(8640001))
Emit(h, "timer after above one day", WaitPeriod())
Emit(h, "timer fractional below one", WaitPeriod(0.5))

o:nValue := 25
Emit(h, "visible field", o:nValue)
Emit(h, "visible method", o:ReadValue())
Emit(h, "visible class method", Sichtbar():FortyTwo())
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION Capture(h, e)
Emit(h, "error", e:Operation + "/" + LTrim(Str(e:SubCode)) + "/" + ;
    LTrim(Str(IIf(ValType(e:Args) == "A", Len(e:Args), 0))) + "/" + IIf(e:CanSubstitute, "S", "-"))
RETURN "substituted"

STATIC PROCEDURE Emit(h, cLabel, x)
DO CASE
CASE ValType(x) == "N"
    x := LTrim(Str(x))
CASE ValType(x) == "L"
    x := IIf(x, "T", "F")
CASE ValType(x) == "C"
    x := "[" + x + "]"
CASE ValType(x) == "U"
    x := "NIL"
ENDCASE
FWrite(h, cLabel + "=" + x + Chr(13) + Chr(10))
RETURN

CREATE CLASS Sichtbar
HIDDEN:
    VAR nHidden
VISIBLE:
    VAR nValue
    METHOD ReadValue
    CLASS METHOD FortyTwo
END CLASS

METHOD ReadValue()
RETURN ::nValue

METHOD FortyTwo()
RETURN 42
