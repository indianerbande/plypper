#include "CLASS(Y).CH"
CREATE CLASS ParBox
EXPORT:
   VAR nVal
   METHOD Show, BaseShow
   CLASS MESSAGE InfoText METHOD ClassInfo ACCESS
END CLASS
METHOD Show
RETURN "base"
METHOD BaseShow
RETURN @:Show()
METHOD ClassInfo
RETURN "class-info"
