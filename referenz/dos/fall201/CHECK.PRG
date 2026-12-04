PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), a := -1, b := -2, c := -3, d := -4
ErrorBlock({|err| Break(err)})
ChyDale_Mo()
Emit(out,"info",{Mou_Presen(),Mou_Numbut(),Mou_Versio(),Mou_Col(),Mou_Row(),Mou_Visibl(),Mou_Numeve(),Mou_Button(),Mou_Button(1),Mou_Button(2),Mou_Button(3)})
Emit(out,"getpos",{Attempt({||Mou_GetPos(@a,@b,@c,@d)}),a,b,c,d})
Emit(out,"moves",{Attempt({||Mou_SetPos(5,9)}),Attempt({||Mou_GetPos(@a,@b)}),a,b,Mou_Row(),Mou_Col()})
Emit(out,"pointer",{Attempt({||Mou_Show()}),Mou_Visibl(),Attempt({||Mou_Show()}),Mou_Visibl(),Attempt({||Mou_Hide()}),Mou_Visibl(),Attempt({||Mou_Hide()}),Mou_Visibl()})
Mou_Start(127)
Emit(out,"event",{Attempt({||Mou_Event(1)}),Attempt({||Mou_GetEve()}),Attempt({||Mou_NumEve()}),Attempt({||Mou_Stop()})})
Emit(out,"double before",{Attempt({||Mou_GetDou()}),Attempt({||Mou_SetDou(12)}),Attempt({||Mou_GetDou()}),Attempt({||Mou_SetDou(-1)}),Attempt({||Mou_GetDou()})})
a:=-1; b:=-2
Emit(out,"motion",{Attempt({||Mou_GetMot(@a,@b,@c,@d)}),a,b,c,d})
Emit(out,"press",{Attempt({||Mou_GetPre(1,@a,@b,@c)}),a,b,c})
Emit(out,"release",{Attempt({||Mou_GetRel(1,@a,@b,@c)}),a,b,c})
Emit(out,"mickeys",{Attempt({||Mou_GetMic(@a,@b,@c,@d)}),a,b,c,d,Attempt({||Mou_SetMic(4,8)}),Attempt({||Mou_GetMic(@a,@b)}),a,b})
Emit(out,"low level",{ValType(Mou_LowLev(3,@a,@b,@c,@d)),a,b,c,d})
Emit(out,"cursor",{Attempt({||Mou_SetCur(0,0,0)}),Attempt({||Mou_SetGCu(0,0,0)}),Attempt({||Mou_CondOf(0,0,10,10)})})
Emit(out,"bounds",{Attempt({||Mou_SetWin(2,3,9,10)}),Attempt({||Mou_SetPos(40,40)}),Attempt({||Mou_GetPos(@a,@b)}),a,b,Attempt({||Mou_Initia()}),Mou_Visibl()})
FClose(out)
ErrorLevel(7)
RETURN
STATIC FUNCTION Attempt(block)
LOCAL caught, result
BEGIN SEQUENCE
   result := Eval(block)
RECOVER USING caught
   IF ValType(caught) == "O"
     result := caught:Subsystem+"/"+LTrim(Str(caught:SubCode))+"/"+caught:Operation
   ELSE
     result := caught
   ENDIF
END SEQUENCE
RETURN result

STATIC PROCEDURE Emit(out,label,value)
LOCAL s := "", t := ValType(value), i
IF t == "A"
   FOR i := 1 TO Len(value)
      Emit(out,label,value[i])
   NEXT
   RETURN
ENDIF
DO CASE
CASE t == "C"
   s := value
CASE t == "N"
   s := LTrim(Str(value))
CASE t == "L"
   s := IIf(value,"T","F")
ENDCASE
FWrite(out,label+"="+t+":"+s+Chr(13)+Chr(10))
RETURN
