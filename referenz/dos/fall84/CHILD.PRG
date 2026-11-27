#include "class(y).ch"
CREATE CLASS ReadChild FROM ReadBase
EXPORT:
    METHOD UpdateExported, ReadProtected, UpdateProtected
END CLASS

METHOD UpdateExported()
    ::nLeft += 2
RETURN ::nLeft

METHOD ReadProtected()
RETURN ::nProtected

METHOD UpdateProtected()
    ::nProtected := 97
RETURN ::nProtected
