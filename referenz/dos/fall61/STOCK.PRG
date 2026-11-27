#include "class(y).ch"
CREATE CLASS Stock
EXPORT:
   CLASS METHOD InitClass
   CLASS VAR nTotal
   CLASS METHOD Bump
   METHOD Init
   METHOD Counted
END CLASS

METHOD InitClass()
   ::nTotal := 10
   RETURN Self

METHOD Bump(nBy)
   ::nTotal := ::nTotal + nBy
   RETURN ::nTotal

METHOD Init()
   ::Class:nTotal := ::Class:nTotal + 1
   RETURN Self

METHOD Counted()
   RETURN ::Class:nTotal
