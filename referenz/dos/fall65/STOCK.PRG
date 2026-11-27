#include "class(y).ch"
CREATE CLASS AuditMeta FROM Class
EXPORT:
   VAR cMark
   METHOD Stamp
END CLASS

METHOD Stamp(cText)
   ::cMark:=cText
   RETURN ::cMark
