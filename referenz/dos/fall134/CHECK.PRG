PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), a:=0,b:=0,v
   Flip_Init(6000)
   FScreen()
   MS_Reset()
   Put(h,"before=",{Is_Pos_Rel()})
   Pos_Size()
   Pos_Size(@a,@b)
   Put(h,"auto=",{a,b})
   Pos_Size(8,3)
   Pos_Size(@a,@b)
   Put(h,"size=",{a,b})
   Pos_Refer(10,20)
   Pos_Refer(@a,@b)
   Put(h,"ref=",{a,b,Is_Pos_Rel()})
   Pos_Refer()
   Put(h,"reset=",{Is_Pos_Rel()})
   Key_Macro("Az")
   Put(h,"macro=",{Key_Press(),KP_Ascii(),KP_Scan()})
   Put(h,"macro2=",{Key_Press(),KP_Ascii(),KP_Scan()})
   v:=Font_Open("missing.@")
   Put(h,"font=",{v})
   a:=Ret_ErrFun()
   b:=Ret_Error()
   Put(h,"err=",{a,b,Ret_ErrFun(),Ret_Error()})
   v:=GraphMode(99)
   Put(h,"mode=",{v,Ret_ErrFun(),Ret_Error()})
   v:=Vw_FlOpen("TEST.VW")
   Put(h,"disk=",{v,File("TEST.VW")})
   v:=View_Open(0,0,31,31,2,1)
   FPset(3,3,7)
   Put(h,"viewport=",{v,FPoint(3,3)})
   View_Close(v,1)
   Put(h,"restored=",{FPoint(3,3)})
   v:=Vw_FlClose()
   Put(h,"close=",{v,File("TEST.VW")})
   TextMode()
   FClose(h)
   ErrorLevel(7)
RETURN
PROCEDURE Put(h,c,a)
   LOCAL n
   FOR n:=1 TO Len(a)
      IF ValType(a[n])=="N"
         c+="/"+LTrim(Str(a[n],12,2))
      ELSEIF ValType(a[n])=="L"
         c+="/"+IIf(a[n],"T","F")
      ELSE
         c+="/"+ValType(a[n])
      ENDIF
   NEXT
   FWrite(h,c+Chr(13)+Chr(10))
RETURN
