#include "class(y).ch"
CREATE CLASS Ticket METACLASS AuditMeta
EXPORT:
   METHOD Label
END CLASS

METHOD Label()
   RETURN "ticket"
