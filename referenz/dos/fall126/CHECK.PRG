PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), f
   Flip_Init(6000)
   FScreen()
   f := FPic_Creat("SAMPLE.PIC",4)
   Put(h,"create",{f,Ret_FSize(f),Ret_PicTyp(f)})
   FPSet(0,0,9)
   FPSet(1,0,4)
   FPSet(2,0,2)
   FPSet(7,0,1)
   FPSet(0,1,7)
   Put(h,"save",{FPic_Get(0,0,7,1,0,f),FPic_Get(0,0,15,2,3,f)})
   Put(h,"slots",{Is_FIndex(f,1),Is_FIndex(f,2),Is_FIndex(f,3),Is_FIndex(f,4)})
   FPic_Close(f)
   f := FPic_Open("SAMPLE.PIC")
   Put(h,"open",{f,Ret_FSize(f),Ret_PicTyp(f)})
   CLS_Screen(2)
   Put(h,"put",{FPic_Put(30,40,1,f),FPoint(30,40),FPoint(31,40),FPoint(37,40),FPoint(30,41),FPoint(38,40)})
   FPSet(30,40,8)
   Put(h,"del",{FPic_Del(1,f),Is_FIndex(f,1),FPic_Put(30,40,1,f),FPoint(30,40)})
   FPic_Close(f)
   Put(h,"pack",{FPic_Pack("SAMPLE.PIC","PACK.TMP")})
   f := FPic_Open("SAMPLE.PIC")
   Put(h,"packed",{Is_FIndex(f,1),Is_FIndex(f,3),FPic_Put(60,70,3,f),FPoint(60,70),FPoint(60,71)})
   FPic_Close(f)
   Put(h,"missing",{FPic_Open("NONE.PIC")})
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
