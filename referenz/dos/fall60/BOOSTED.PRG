#include "class(y).ch"

CREATE CLASS Boosted INHERIT Counter
EXPORT:
   METHOD Step
   METHOD ProtectedValue
END CLASS

METHOD Step(nAmount)
   RETURN ::Super:Step(nAmount*2)

METHOD ProtectedValue()
   RETURN ::Super:ProtectedValue()
