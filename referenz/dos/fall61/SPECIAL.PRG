#include "class(y).ch"
CREATE CLASS Special INHERIT Stock
EXPORT:
   CLASS METHOD InitClass
END CLASS

METHOD InitClass()
   ::nTotal := 100
   RETURN Self
