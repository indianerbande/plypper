PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), v
   Flip_Init(6000)
   Put(h,"before=",{Ret_Card(),Ret_Disply(),GraphMode(9),Ret_Card(),Ret_Disply()})
   SET_DISPLY(4)
   Put(h,"explicit=",{GraphMode(9),Ret_Card(),Ret_Disply()})
   Set_Disply(9)
   Put(h,"herc=",{GraphMode(9),GraphMode(5),Ret_Card(),Ret_Disply()})
   Set_Disply(5)
   Put(h,"att=",{GraphMode(5),Ret_Card(),Ret_Disply()})
   Set_Disply(1)
   GraphMode(1)
   FScreen()
   FColor(2,1)
   Put(h,"cga=",{Ret_Bios(),GrMax_X(),GrMax_Y(),Ret_Card(),Ret_Disply()})
   v:=FPic_Creat("FOUR.PIC",1)
   FPset(0,2,1)
   FPset(1,2,2)
   FPset(2,2,3)
   FPset(4,2,5)
   FPset(6,2,2)
   Put(h,"pixels=",{FPoint(0,2),FPoint(1,2),FPoint(2,2),FPoint(4,2)})
   Put(h,"pic=",{Ret_PicTyp(v),FPic_Get(0,2,7,2,1,v),FPic_Close(v)})
   v:=FPic_Open("FOUR.PIC")
   CLS_Screen()
   FPic_Put(0,0,1,v)
   Put(h,"read=",{FPoint(1,0),FPoint(4,0),FPic_Close(v)})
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
