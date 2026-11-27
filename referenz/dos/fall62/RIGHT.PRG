#include "class(y).ch"
CREATE CLASS RightArm INHERIT Root
EXPORT:
   METHOD Branch
   METHOD Label
END CLASS

METHOD Branch()
   RETURN "right"

METHOD Label()
   RETURN "right label"
