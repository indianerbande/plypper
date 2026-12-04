PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), frames := FCreate("EDGES.BIN")
LOCAL word, i, v, s, t, title, size, border, dbl, rev, alphabet := FCreate("CASEMAP.BIN")
MEMVAR suffix
PRIVATE suffix := "before"
SetColor("W/B,N/W")
CLS
Emit(out,"RCMENU",RCMenu())
Emit(out,"RCSTRING",RCString())
Emit(out,"RCADD",RCAdd())
FOR i := 1 TO 5
   word := {"mIXeD", "a", "", Chr(132)+"BC", "  ABC"}[i]
   Emit(out,"name",Upright(@word))
   Emit(out,"stored",word)
NEXT
FOR i := 0 TO 255
   FWrite(alphabet,Upright(Chr(i)+Chr(i)))
NEXT
FClose(alphabet)
word := NIL
Emit(out,"nil case",Upright(@word))
Emit(out,"nil argument",word)
FOR i := 1 TO 5
   s := {"DIR.X\REPORT.OLD.TXT",".profile","TRAIL.","",NIL}[i]
   t := s
   Emit(out,"suffix",Extension(@s))
   Emit(out,"suffix in caller",suffix)
   Emit(out,"extension argument",s)
   Emit(out,"stem",DelExt(@t))
   Emit(out,"stem argument",t)
NEXT
FOR i := 1 TO 6
   s := {"7","12345","-8","abc","  9","6"}[i]
   size := {3,3,4,4,0,-1}[i]
   Emit(out,"padded",LeadingZero(@s,@size))
   Emit(out,"pad argument",s)
NEXT
FOR i := 1 TO 7
   v := {"ja","yes","1","NO"," true","",NIL}[i]
   Emit(out,"logical",Logical(@v))
   Emit(out,"logical argument",v)
NEXT
SET DATE GERMAN
SET CENTURY ON
FOR i := 1 TO 9
   v := {"abc", .T., .F., 25.75, -3, CToD("02.11.1999"), NIL, {2}, {||.T.}}[i]
   Emit(out,"converted",ConvertX2C(v))
NEXT
FOR i := 1 TO 5
   border := {"W/B","N/W","G+/B*","R",""}[i]
   Emit(out,"edge colors",KantenFarbe(@border))
   Emit(out,"color argument",border)
NEXT
FOR i := 1 TO 4
   dbl := i>2
   rev := i==2 .OR. i==4
   title := "N/W"
   Emit(out,"edge",Kante(1,2,5,14,@title,@dbl,@rev))
   Emit(out,"edge argument",title)
   FWrite(frames,SaveScreen(0,0,6,16))
NEXT
dbl := NIL
rev := NIL
Kante(1,2,5,14,"W/B",@dbl,@rev)
Emit(out,"default double",dbl)
Emit(out,"default reverse",rev)
Emit(out,"bad case",Attempt({|| Upright(1)}))
Emit(out,"bad logical",Attempt({|| Logical(1)}))
Emit(out,"bad extension",Attempt({|| Extension(.F.)}))
Emit(out,"bad stem",Attempt({|| DelExt(1)}))
Emit(out,"bad zero number",Attempt({|| LeadingZero(7,3)}))
Emit(out,"bad zero width",Attempt({|| LeadingZero("7","3")}))
Emit(out,"bad edge flag",Attempt({|| Kante(1,2,5,14,"W/B",1)}))
CheckSubstitutions(out)
FClose(out)
FClose(frames)
ErrorLevel(7)
RETURN

STATIC PROCEDURE CheckSubstitutions(out)
LOCAL flag := 4, name := 7, number := .F., width := "3"
LOCAL old := ErrorBlock({|e| Substitute(out,e)})
Emit(out,"resume logical",Logical(@flag))
Emit(out,"resume logical argument",flag)
Emit(out,"resume name",Upright(@name))
Emit(out,"resume name argument",name)
Emit(out,"resume number",LeadingZero(@number,3))
Emit(out,"resume number argument",number)
Emit(out,"resume width",LeadingZero("5",width))
ErrorBlock(old)
RETURN

STATIC FUNCTION Substitute(out,e)
Emit(out,"recover",e:Operation)
DO CASE
CASE e:Operation=="LEFT"
    RETURN "y"
CASE e:Operation=="LEN"
    RETURN 2
CASE e:Operation=="VAL"
    RETURN 21
CASE e:Operation=="REPLICATE"
    RETURN "00"
ENDCASE
Break(e)
RETURN NIL

STATIC FUNCTION Attempt(block)
LOCAL old := ErrorBlock({|err| Break(err)}), result, e
BEGIN SEQUENCE
   result := Eval(block)
RECOVER USING e
   result := e:Subsystem+"/"+LTrim(Str(e:SubCode))+"/"+e:Operation
END SEQUENCE
ErrorBlock(old)
RETURN result

STATIC PROCEDURE Emit(out,label,value)
LOCAL kind := ValType(value), printed := ""
DO CASE
CASE kind=="C"
   printed := value
CASE kind=="L"
   printed := IIf(value,"T","F")
CASE kind=="N"
   printed := AllTrim(Str(value))
ENDCASE
FWrite(out,label+"="+kind+":"+printed+Chr(13)+Chr(10))
RETURN
