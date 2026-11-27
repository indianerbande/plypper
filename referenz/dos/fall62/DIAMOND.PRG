#include "class(y).ch"
CREATE CLASS Diamond FROM LeftArm, RightArm
EXPORT:
   METHOD Chosen
END CLASS

METHOD Chosen()
   RETURN ::RightArm:Branch()
