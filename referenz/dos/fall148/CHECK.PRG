PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), a := KeyInput(), b := KeyInput(), e
LOCAL old := ErrorBlock({|err| Break(err)}), before := SaveScreen(0,0,24,79)
LOCAL seed := Space(10), result, copy, width, pic, value, title, msg
MEMVAR hModal
PRIVATE hModal := h
SET DATE GERMAN
SET CENTURY ON
Emit(h,"instance",ValType(a))
Emit(h,"class",a:ClassName())
Emit(h,"class handle type",ValType(a:ClassH()))
Emit(h,"shared class handle",a:ClassH()==b:ClassH())
Emit(h,"initial",State(a))
Emit(h,"protected window",a:oWindow := "outside")
BEGIN SEQUENCE
   a:Read()
RECOVER USING e
   Emit(h,"read before configuration",Details(e))
END SEQUENCE
BEGIN SEQUENCE
   AllTrim()
RECOVER USING e
   Emit(h,"trim missing argument",e:Operation+"/"+Show(e:SubCode)+"/"+ValType(e:Args))
END SEQUENCE
Emit(h,"conversion nil",X2C(NIL))
Emit(h,"conversion character",X2C("  text "))
Emit(h,"conversion logical",X2C(.T.))
Emit(h,"conversion number",X2C(-23.75))
Emit(h,"conversion date",X2C(CToD("04.12.1996")))
Emit(h,"conversion array",X2C({1,2}))
Emit(h,"conversion block",X2C({|| 7}))
Emit(h,"conversion object",X2C(a))
BEGIN SEQUENCE
   a:NewKeyInput("start","!!!!!",5,"Choose|second","Title")
RECOVER USING e
   Emit(h,"constructor error",Details(e))
END SEQUENCE
Emit(h,"partially initialized",State(a))
Emit(h,"independent instance",State(b))
BEGIN SEQUENCE
   Eingabe(seed,,10,"Filter setzen","Geben Sie die Nennweite an!")
RECOVER USING e
   Emit(h,"lager filter error",Details(e))
END SEQUENCE
Emit(h,"screen unchanged",before==SaveScreen(0,0,24,79))
Emit(h,"filter argument",Len(seed))
a:Value := "preset"
result := a:NewKeyInput("ignored","99",2,"other","different")
Emit(h,"early return",ValType(result))
Emit(h,"preserved state",State(a))
result:Value := "shared"
Emit(h,"returned instance",a:Value)
copy := OClone(a)
copy:Value := "copy"
Emit(h,"clone class",copy:ClassName())
Emit(h,"clone value",copy:Value)
Emit(h,"source value",a:Value)
ErrorBlock({|err| Substitute(h,err)})
Emit(h,"standalone substituted trim",AllTrim(NIL))
b:Original := "before trim"
result := b:NewKeyInput(12.5,NIL,6,42,.F.)
Emit(h,"substituted numeric",State(result))
result := KeyInput():NewKeyInput(@value,@pic,@width,@msg,@title)
Emit(h,"substituted defaults",State(result))
Emit(h,"reference defaults",Show(value)+"/"+Show(pic)+"/"+Show(width)+"/"+Show(msg)+"/"+Show(title))
ErrorBlock({|err| Break(err)})
BEGIN SEQUENCE
   result:Hide()
RECOVER USING e
   Emit(h,"hide before read",e:Subsystem+"/"+Show(e:SubCode)+"/"+e:Operation)
END SEQUENCE
BEGIN SEQUENCE
   result:Read()
RECOVER USING e
   Emit(h,"read without system",e:Subsystem+"/"+Show(e:SubCode)+"/"+e:Operation)
END SEQUENCE
ErrorBlock({|err| Substitute(h,err)})
MakeSystem()
b := KeyInput():NewKeyInput("v","XXXXX",5,"Choose","Title")
before := SaveScreen(0,0,24,79)
result := b:Read()
Emit(h,"read result",result:ClassName())
Emit(h,"geometry",Show(b:Top)+"/"+Show(b:Left)+"/"+Show(b:Bottom)+"/"+Show(b:Right))
Emit(h,"window class",b:oWindow:ClassName())
Emit(h,"updated value",b:Value)
Emit(h,"visible dialog",before!=SaveScreen(0,0,24,79))
result := b:Hide()
Emit(h,"hide result",result:ClassName())
Emit(h,"hide restores screen",before==SaveScreen(0,0,24,79))
Emit(h,"wrapper result",Eingabe("pre","XXXXX",5,"first","second"))
ErrorBlock(old)
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION State(o)
RETURN Show(o:Top)+"/"+Show(o:Left)+"/"+Show(o:Bottom)+"/"+Show(o:Right)+"/"+;
       Show(o:Headline)+"/"+Show(o:Message)+"/"+Show(o:Picture)+"/"+;
       Show(o:Original)+"/"+Show(o:MaxWidth)+"/"+Show(o:Value)+"/"+;
       Show(o:VarType)+"/"+Show(o:oWindow)

STATIC FUNCTION Show(v)
DO CASE
CASE ValType(v)=="C"
   RETURN "["+v+"]"
CASE ValType(v)=="N"
   RETURN LTrim(Str(v))
CASE ValType(v)=="L"
   RETURN IIf(v,"T","F")
ENDCASE
RETURN ValType(v)

STATIC FUNCTION Details(e)
RETURN e:Subsystem+"/"+Show(e:SubCode)+"/"+Show(e:GenCode)+"/"+e:Operation+"/"+;
       e:Description+"/"+Show(e:CanSubstitute)+Show(e:CanDefault)+Show(e:CanRetry)+"/"+;
       ValType(e:Args)+LTrim(Str(Len(e:Args)))+":"+ValType(e:Args[1])

STATIC FUNCTION Substitute(h,e)
Emit(h,"substitute",Details(e))
RETURN "recovered"

STATIC PROCEDURE Emit(h,label,v)
FWrite(h,label+"="+Show(v)+Chr(13)+Chr(10))
RETURN


FUNCTION ReadModal(fields)
LOCAL field := fields[1]
MEMVAR hModal
Emit(hModal,"dialog title",CharOdd(ScreenStr(8,33,13)))
Emit(hModal,"dialog message",CharOdd(ScreenStr(10,35,8)))
Emit(hModal,"dialog colors",Show(Asc(CharEven(ScreenStr(8,33,1))))+"/"+;
     Show(Asc(CharEven(ScreenStr(10,35,1)))))
Emit(hModal,"modal fields",Len(fields))
Emit(hModal,"modal class",field:ClassName())
Emit(hModal,"modal position",Show(field:Row)+"/"+Show(field:Col))
Emit(hModal,"modal name",field:Name)
Emit(hModal,"modal picture",field:Picture)
Emit(hModal,"modal colors",field:ColorSpec)
Emit(hModal,"modal initial",Eval(field:Block))
Eval(field:Block," chg ")
Emit(hModal,"modal update",Eval(field:Block))
RETURN NIL
