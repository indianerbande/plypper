#include "class(y).ch"

CREATE CLASS Counter
   VAR nValue
   METHOD HiddenValue
PROTECTED:
   METHOD ProtectedValue
EXPORT:
   VAR cLabel
   METHOD Init
   METHOD Value
   METHOD Step
   METHOD Double
   METHOD Link
   METHOD Bump
END CLASS

METHOD Init(nStart)
   ::nValue := nStart
   RETURN Self

METHOD Value()
   RETURN ::nValue

METHOD Step(nStep)
   ::nValue := ::nValue + nStep
   RETURN ::nValue

METHOD HiddenValue()
   RETURN ::nValue * 2

METHOD Double()
   RETURN ::HiddenValue()

METHOD ProtectedValue()
   RETURN ::nValue + 1

METHOD Link()
   RETURN Self

METHOD Bump(nArg)
   nArg := nArg + ::nValue
   RETURN nArg
