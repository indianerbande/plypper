#include "CLASS(Y).CH"
PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), o := Locker():New(), klass := Locker()
   ErrorBlock({|err| Failed(h,err)})
   o:Absent()
   Eval({|| o:token})
   o:Secret()
   Eval({|| o:guard})
   o:Protect()
   o:token := 1
   o:guard := 1
   o:Missing := 1
   Eval({|| klass:nHid})
   klass:nHid := 1
   Eval({|| (1):Absent()})
   Eval({|| klass:token})
   FClose(h)
   ErrorLevel(7)
RETURN
STATIC PROCEDURE Failed(h,e)
   FWrite(h,e:subsystem+"/"+LTrim(Str(e:subCode))+"/"+e:operation+"/"+e:description+"/"+LTrim(Str(e:genCode))+"/"+LTrim(Str(e:severity))+IIf(e:canSubstitute,"/T","/F")+Chr(13)+Chr(10))
RETURN
CREATE CLASS Locker
HIDDEN:
   VAR token
   CLASS VAR nHid
   METHOD Secret
PROTECTED:
   VAR guard
   METHOD Protect
END CLASS
METHOD Secret
RETURN 1
METHOD Protect
RETURN 2
