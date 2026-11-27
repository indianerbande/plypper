#include "class(y).ch"
CREATE CLASS InitChild FROM InitBase
EXPORT:
    METHOD Init, Reset
END CLASS

METHOD Init(nInitial), ;
    (nInitial + 1)
    ::cTrace += "/child"
    ::nValue += nInitial
RETURN Self

METHOD Reset(nInput), Seed(nInput * 2)
    ::cTrace += "/reset"
RETURN ::State()
