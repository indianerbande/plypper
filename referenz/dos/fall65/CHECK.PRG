PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), a,b
a:=Ticket()
Emit(h,"class belongs to custom meta",a:Class()==AuditMeta())
Emit(h,"custom meta name",a:ClassName())
Emit(h,"class can receive meta method",a:Stamp("deployed"))
Emit(h,"class keeps meta property",Ticket():cMark)
b:=a:New()
Emit(h,"instance owns correct class",b:Class()==a)
Emit(h,"instance name",b:ClassName())
Emit(h,"instance method",b:Label())
Emit(h,"class is an instance of meta",a:IsKindOf(AuditMeta()))
FClose(h)
ErrorLevel(7)
RETURN
STATIC PROCEDURE Emit(h,k,v)
LOCAL c
IF ValType(v)=="L"
   c:=IIf(v,"yes","no")
ELSE
   c:=v
ENDIF
FWrite(h,k+"="+c+Chr(13)+Chr(10))
RETURN
