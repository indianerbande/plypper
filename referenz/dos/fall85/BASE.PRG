#include "class(y).ch"
CREATE CLASS InitBase
EXPORT:
    VAR cTrace, nValue
    METHOD Init, Seed, State
END CLASS

METHOD Init(nInitial), ()
    ::nValue := IIf(ValType(nInitial) == "U", 0, nInitial)
    ::cTrace := "base"
RETURN Self

METHOD Seed(nSeed)
    ::nValue := nSeed
    ::cTrace += "/seed"
RETURN NIL

METHOD State()
RETURN ::cTrace + ":" + LTrim(Str(::nValue))
