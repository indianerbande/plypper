#include "class(y).ch"
CREATE CLASS InitEmpty FROM InitBase
EXPORT:
    METHOD Init
END CLASS

METHOD Init, ()
    ::cTrace += "/empty"
RETURN Self
