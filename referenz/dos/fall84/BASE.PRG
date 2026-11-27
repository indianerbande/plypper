#include "class(y).ch"
CREATE CLASS ReadBase
HIDDEN:
    VAR nHidden RO
PROTECTED:
    VAR nProtected RO
EXPORT:
    VAR nLeft, nRight READONLY
    CLASS VAR nTotal READONLY
    METHOD Init, UpdateBase, ProtectedValue, SetHidden
    CLASS METHOD InitClass
END CLASS

METHOD Init()
    ::nLeft := 10
    ::nRight := 20
    ::nProtected := 30
RETURN Self

METHOD UpdateBase()
    ::nProtected += 1
RETURN ::nProtected

METHOD ProtectedValue()
RETURN ::nProtected

METHOD SetHidden()
    ::nHidden := 43
RETURN ::nHidden

METHOD InitClass()
    ::nTotal := 70
RETURN Self
