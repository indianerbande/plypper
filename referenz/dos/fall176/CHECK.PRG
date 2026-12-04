EXTERNAL DIOCalc, DIOEdit, DIOHelp, DIOPrint, GetChoice

PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), text, version, i
LOCAL GetList := {}, fieldText := "abcd", calcKeys := "", key
LOCAL trims := {"5.1000","0","000","","100.00","0  "}
MEMVAR M_ITEM, M_P
FIELD QTY
WinBorderColor("W/B")
WinTextColor("N/W")
WinTitleColor("G+/B")
WriteVal(out, "window", OpenWin("MAIN",1,1,18,55))
WriteVal(out, "text color", WinTextColor())
FOR i := 1 TO Len(trims)
   text := trims[i]
   WriteVal(out, "trim", ZeroRTrim(@text))
   WriteVal(out, "argument", text)
NEXT
version := DIOComp()
WriteVal(out, "version", GetVers())
WriteVal(out, "registration", version)
WriteVal(out, "leap day", AddQ("200002282359", 1))
WriteVal(out, "menu", MenuInit())
WriteVal(out, "level", SubLevel(1,2,3,4,9))
WriteVal(out, "item", MenuItem("END","Exit","Close",7))
WriteVal(out, "path", M_ITEM)
WriteVal(out, "columns", M_P[4])
WriteVal(out, "pop", PopLevel())
WriteVal(out, "quit menu", MenuQuit())
WriteVal(out, "quit key", Inkey())
Keyboard "x2x+3x"+Chr(13)
WriteVal(out, "calculator", DIOCalc())
DO WHILE (key := Inkey()) != 0
   calcKeys += Chr(key)
ENDDO
WriteVal(out, "calculator value", SubStr(calcKeys,4))
WriteVal(out, "message", MsgLine("Ready"))
WriteVal(out, "device", ValDevice("LPT2"))
DbCreate("SAMPLE",{{"QTY","N",3,0}})
WriteVal(out, "use", NetUse("SAMPLE","ITEM","E",1))
WriteVal(out, "append", NetAppend())
REPLACE QTY WITH 12
WriteVal(out, "lock", NetRLock())
WriteVal(out, "record", ITEM->QTY)
WriteVal(out, "close table", CloseFile("ITEM"))
WriteVal(out, "num off", NumOff())
WriteVal(out, "num on", NumOn())
WriteVal(out, "read exit old", ReadExit(.T.))
WriteVal(out, "read exit on", ReadExit())
@ 6,5 GET fieldText
Keyboard Chr(5)+Chr(27)
READ
WriteVal(out, "exit at first GET", LastKey())
Keyboard ""
WriteVal(out, "read exit reset", ReadExit(.F.))
@ 6,5 GET fieldText
Keyboard Chr(5)+Chr(27)
READ
WriteVal(out, "stay at first GET", LastKey())
WriteVal(out, "close window", CloseWin())
FClose(out)
ErrorLevel(7)
RETURN

STATIC PROCEDURE WriteVal(out,label,value)
LOCAL s := "", t := ValType(value)
DO CASE
CASE t == "C"
   s := value
CASE t == "N"
   s := AllTrim(Str(value))
CASE t == "L"
   s := IIf(value,"T","F")
ENDCASE
FWrite(out,label+"="+t+":"+s+Chr(13)+Chr(10))
RETURN

FUNCTION SVFunc()
RETURN NIL
FUNCTION SVAlias()
RETURN NIL
