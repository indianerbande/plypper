PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), i, item, old := ErrorBlock({|e| Break(e)})
LOCAL paths := {"", "file", "C:", "C:file", "C:\", "C:\one", "C:\one\", ;
                "C:\one\two", "C:\one\two\", "\\srv\share\name.ext", ;
                "a/b.c/d", "a.b\file", "  a.b.c  ", ".hidden", "name.", ;
                "a\\b", "abc", ".", "..", Chr(132)+"\"+Chr(148)+".ZIP"}
LOCAL mixed := {NIL, .F., .T., -12.375, CToD(""), {}, {1,2}, {|| 1}, KeyInput()}
LOCAL text := {"", "  text  ", "  +012.30x", "-.5", ".5", "-0.5", " +.5", "0.", "1E3", "12,75", ;
               "9.2.3", Chr(9)+"42", "1234567890", "12345678901", "123456789012345", ;
               "    1.0", "        123.45", "12345678901.2", " x.0", ;
               "123456789012345678901", "-1234567890", " 00000000001", ;
               "    -123456789", "9999999999", "-9999999999", "  ", ".", "-", "-.0"}
FIELD note
FOR i := 1 TO Len(paths)
   PathTest(h,paths[i])
NEXT
FOR i := 1 TO Len(mixed)
   PathTest(h,mixed[i])
   CvtTest(h,mixed[i])
NEXT
FOR i := 1 TO Len(text)
   CvtTest(h,text[i])
   WriteIt(h,"numeric text "+Show(text[i]),Cvt2Char(Cvt2Num(text[i])))
   WriteIt(h,"VAL width "+Show(text[i]),Show(Str(Cvt2Num(text[i]))))
NEXT
CvtTest(h,0)
CvtTest(h,1234567.89)
SET DATE GERMAN
SET CENTURY ON
item := CToD("04.12.1996")
CvtTest(h,item)
SET DATE AMERICAN
SET CENTURY OFF
CvtTest(h,item)
TryIt(h,"missing path",{|| DelPath()})
TryIt(h,"missing extension",{|| DelExtension()})
TryIt(h,"missing directory",{|| DelLastDir()})
TryIt(h,"missing character",{|| Cvt2Char()})
TryIt(h,"missing number",{|| Cvt2Num()})
DbCreate("MEMOS",{{"NOTE","M",10,0}})
USE MEMOS NEW
APPEND BLANK
REPLACE note WITH "  17.50 memo"
CvtTest(h,note)
PathTest(h,note)
WriteIt(h,"memo matches text",Show(note == "  17.50 memo"))
WriteIt(h,"memo compares text",Show(note = "  17.50 memo"))
item := note
WriteIt(h,"memo assignment",Show(item))
WriteIt(h,"memo returned",Show(PassValue(note)))
WriteIt(h,"memo from block",Show(Eval({|| note})))
item := {note}
WriteIt(h,"memo array element",Show(item[1]))
REPLACE note WITH "A\B\C"
PathTest(h,note)
USE
item := "C:\one\two\"
WriteIt(h,"parent by value",DelLastDir(item))
WriteIt(h,"source by value",item)
SetAtLike(1,".")
TryIt(h,"wildcard extension",{|| DelExtension("file.txt")})
SetAtLike(1,"\")
TryIt(h,"wildcard path",{|| DelPath("C:\one\two")})
TryIt(h,"wildcard parent",{|| DelLastDir("C:\one\two")})
SetAtLike(0)
TryIt(h,"short export",{|| DelExtensi("report.tar.gz")})
ErrorBlock({|err| RecoverValue(h,err)})
TryIt(h,"substituted path",{|| DelPath(NIL)})
TryIt(h,"substituted extension",{|| DelExtension(12)})
ErrorBlock({|err| IIf(err:Operation=="$",.T.,RecoverValue(h,err))})
TryIt(h,"substituted extension true",{|| DelExtension(12)})
ErrorBlock(old)
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE PathTest(h,v)
LOCAL prefix := "path "+Show(v)+" "
TryIt(h,prefix+"file",{|| DelPath(@v)})
TryIt(h,prefix+"extension",{|| DelExtension(@v)})
TryIt(h,prefix+"parent",{|| DelLastDir(@v)})
WriteIt(h,prefix+"argument",Show(v))
RETURN

STATIC PROCEDURE CvtTest(h,v)
LOCAL prefix := "convert "+Show(v)+" "
TryIt(h,prefix+"character",{|| Cvt2Char(@v)})
TryIt(h,prefix+"number",{|| Cvt2Num(@v)})
WriteIt(h,prefix+"argument",Show(v))
RETURN

STATIC PROCEDURE TryIt(h,label,action)
LOCAL e, v, detail, i
BEGIN SEQUENCE
   v := Eval(action)
   WriteIt(h,label,Show(v))
RECOVER USING e
   detail := e:Subsystem+"/"+LTrim(Str(e:SubCode))+"/"+e:Operation
   IF ValType(e:Args)=="A"
      FOR i := 1 TO Len(e:Args)
         detail += "/"+Show(e:Args[i])
      NEXT
   ENDIF
   WriteIt(h,label,detail)
END SEQUENCE
RETURN

STATIC FUNCTION Show(v)
LOCAL t := ValType(v)
DO CASE
CASE t=="C" .OR. t=="M"
   RETURN t+"["+v+"]"
CASE t=="N"
   RETURN t+"["+LTrim(Str(v,22,6))+"]"
CASE t=="L"
   RETURN IIf(v,"T","F")
CASE t=="D"
   RETURN t+"["+DToS(v)+"]"
ENDCASE
RETURN t

STATIC PROCEDURE WriteIt(h,label,value)
FWrite(h,label+"="+value+Chr(13)+Chr(10))
RETURN

STATIC FUNCTION RecoverValue(h,e)
WriteIt(h,"substitute "+e:Operation,LTrim(Str(e:SubCode)))
DO CASE
CASE e:Operation=="LEN"
   RETURN 6
CASE e:Operation=="$"
   RETURN .F.
ENDCASE
RETURN "fixed"

STATIC FUNCTION PassValue(v)
RETURN v
