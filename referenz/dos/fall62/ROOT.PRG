#include "class(y).ch"
CREATE CLASS Root
   VAR nShared
EXPORT:
   METHOD Init
   METHOD Label
   METHOD Current
   METHOD Increment
END CLASS

METHOD Init(nStart)
   ::nShared := nStart
   RETURN Self

METHOD Label()
   RETURN "root"

METHOD Current()
   RETURN ::nShared

METHOD Increment()
   ::nShared := ::nShared + 1
   RETURN ::nShared
