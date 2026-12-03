PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), f,n,x,y,s,a:=0,b:=0
   Flip_Init(6000)
   FScreen()
   Put(h,"default",{Font_Curr(),Font_Size(0),Font_Size(1),Font_Size(2),Font_Size(3),Line_Len(1,"AB")})
   f := Font_Open("TESTFONT.@")
   Put(h,"loaded",{f,Font_Size(f),Line_Len(f,"AB"),Font_Align(f),Fret_Type(f)})
   Font_New(f)
   Put(h,"colors",{Font_Color(f,@a,@b),a,b})
   Font_Color(f,9,2)
   Say_Text(20,30,"AB")
   Put(h,"baseline",{FPoint(20,25),FPoint(20,26),FPoint(21,26),FPoint(27,30),FPoint(28,30)})
   Font_Align(f,0)
   FOR n := 0 TO 3
      CLS_Screen()
      Font_Rotat(f,n)
      Say_Text(20,30,"A")
      FOR y := 26 TO 34
         s := ""
         FOR x := 16 TO 24
            s += SubStr("0123456789ABCDEF",1+FPoint(x,y),1)
         NEXT
         FWrite(h,s+Chr(13)+Chr(10))
      NEXT
   NEXT
   Put(h,"fixed",{Say_Fixed(@a,@b,1),a,b})
   Font_Close(f)
   Put(h,"closed",{Font_Curr(),Font_Size(f),Font_Open("MISSING.@")})
   TextMode()
   FClose(h)
   ErrorLevel(7)
RETURN

PROCEDURE Put(h,c,a)
   LOCAL n
   FOR n := 1 TO Len(a)
      c += "/" + LTrim(Str(a[n],12,0))
   NEXT
   FWrite(h,c+Chr(13)+Chr(10))
RETURN
