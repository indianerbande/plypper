PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), i, test, id
MEMVAR M_ITEM, M_M, M_P, M_MA, M_PA, M_CLOSING, M_HELPAV, W_SONE
Put(out,"before init",Attempt({||PopLevel()}))
Put(out,"init",MenuInit())
Put(out,"path",M_ITEM)
Put(out,"closing",M_CLOSING)
Put(out,"help",M_HELPAV)
Put(out,"root",SubLevel(2,1,3,7,24))
Dump(out,"root settings",M_P)
Put(out,"path",M_ITEM)
Put(out,"file",MenuItem("","File","Open file menu",4))
Put(out,"path",M_ITEM)
Put(out,"child",SubLevel(2,2,4,5,14,.F.))
Dump(out,"child settings",M_PA)
Put(out,"open",MenuItem("OPEN","Open","Choose a file"))
Put(out,"path",M_ITEM)
Put(out,"exit",MenuItem("EXIT","Exit","End",12))
FOR i := 1 TO 4
   Dump(out,"child items",M_MA[i])
NEXT
Put(out,"pop",PopLevel())
Put(out,"path",M_ITEM)
Put(out,"edit",MenuItem("EDIT","Edit","Edit item",13))
FOR i := 1 TO 4
   Dump(out,"root items",M_M[i])
NEXT
Put(out,"full",Attempt({||MenuItem("X","Excess","",19)}))
Put(out,"after full",M_ITEM)
Put(out,"pop",PopLevel())
Put(out,"empty pop",PopLevel())
Put(out,"path",M_ITEM)
Put(out,"missing count",SubLevel())
Put(out,"empty level size",Len(M_M[1]))
Put(out,"empty add",Attempt({||MenuItem("A")}))
MenuInit()
Put(out,"negative count",Attempt({||SubLevel(-1)}))
Put(out,"fractional count",SubLevel(2.5))
Put(out,"actual count",Len(M_M[1]))
Put(out,"stored count",M_P[6])
FOR i := 0 TO 4
   SetCursor(i)
   Put(out,"cursor",CursorStat())
NEXT
NumOff()
Put(out,"num off",KSetNum())
NumOn()
Put(out,"num on",KSetNum())
id := Replicate(Chr(0),75)
FOR i := 1 TO 7
   test := {1,9,10,11,74,75,76}[i]
   Put(out,"check byte "+AllTrim(Str(test)),CheckID(Stuff(id+" ",test,1,Chr(254))))
NEXT
FOR i := 1 TO 75
   id := Stuff(id,i,1,Chr(i+100))
NEXT
Put(out,"mixed checksum",CheckID(id))
Put(out,"suffix",CheckID(id+"ignored"))
WinTextColor("W/R")
WinBorderColor("W/B")
SetPrc(7,8)
SetPos(11,17)
OpenWin("ONE",2,3,4,11,"N")
Put(out,"printer row",PRow())
Put(out,"saved row",W_SONE[5])
Put(out,"saved col",W_SONE[6])
Put(out,"bare row",Row())
Put(out,"bare col",Col())
W_SONE[5] := 12
W_SONE[6] := 20
CloseWin()
Put(out,"restored row",Row())
Put(out,"restored col",Col())
FClose(out)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Dump(out,label,a)
LOCAL i
FOR i := 1 TO Len(a)
   Put(out,label,a[i])
NEXT
RETURN

STATIC PROCEDURE Put(out,label,v)
LOCAL t := ValType(v), s := ""
DO CASE
CASE t=="C"
   s := v
CASE t=="N"
   s := AllTrim(Str(v))
CASE t=="L"
   s := IIf(v,"T","F")
ENDCASE
FWrite(out,label+"="+t+":"+s+Chr(13)+Chr(10))
RETURN
STATIC FUNCTION Attempt(block)
LOCAL old := ErrorBlock({|e| Break(e)}), e, result
BEGIN SEQUENCE
   result := Eval(block)
RECOVER USING e
   result := e:Subsystem+"/"+AllTrim(Str(e:SubCode))+"/"+e:Operation
END SEQUENCE
ErrorBlock(old)
RETURN result

FUNCTION SwitchColor(c)
RETURN Token(c,"/",2)+"/"+Token(c,"/",1)

FUNCTION SVFunc()
RETURN NIL

FUNCTION SVAlias()
RETURN NIL
