PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), n, a := 0, b := 0, c := 0, d := 0
   LOCAL e := 0, f := 0, g := 0
   LOCAL degree := 9, lower := 2, upper := 8, GetList := {}
   Flip_Init(6000)
   InitData(3)
   Grf_Colors(@a,@b,@c,@d,@e,@f,@g)
   Put(h,"colors",{a,b,c,d,e,f,g})
   Grf_Colors(1,2,3,4,5,6,7)
   Grf_Colors(@a,@b,@c,@d,@e,@f,@g)
   Put(h,"colors-changed",{a,b,c,d,e,f,g})
   Mark_Size(@a,@b)
   Put(h,"mark",{a,b})
   Mark_Size(100,75)
   Mark_Size(@a,@b)
   Put(h,"mark-changed",{a,b})
   Put(h,"style",{Set_Style(1),Set_Style(2),Set_Style(1,8),Set_Style(1,11)})
   Put(h,"fonts",{Set_G_Font(3),Set_L_Font(2),Set_S_Font(3)})
   FWrite(h,"legend="+Legend_Set(1,"West")+Chr(13)+Chr(10))
   FWrite(h,"too-long="+Legend_Set(1,"012345678901234567890")+Chr(13)+Chr(10))
   Put(h,"axes",{Set_XSkip(0),Set_YSkip(3,2),Set_YSkip(),Set_XSpace(1),Set_YSpace(1),Set_Olap(0),Set_ZLine(-3)})
   FOR n := 0 TO 16
      Store_Data(n,2+3*n+4*n*n+5*n*n*n,n)
   NEXT
   FOR n := 1 TO 4
      Poly_Fit(1,n,0)
      Put(h,"degree"+Str(n,1),{Ret_DF(),Ret_R2(),Ret_BCoef(0),Ret_BCoef(1),Ret_BCoef(2),Ret_BCoef(3)})
   NEXT
   Put(h,"segments",{Poly_Seg(5),Spline_Seg(5)})
   Flp_Reset()
   Put(h,"reset",{Ret_Count(),Set_G_Font(),Set_Style(1),Set_XSkip(),Set_YSpace(),Set_Olap(),Ret_DF()})
   InitData(2)
   Store_Data(3,3)
   Store_Data(8,8)
   Set_Type(1,1)
   Set_XLog(1)
   Set_YLog(1)
   Auto_Scale()
   Put(h,"log",{Ret_XLow(),Ret_XUp(),Ret_YLow(),Ret_YUp(),Ret_XStep(),Ret_YStep()})
   Flp_Reset()
   InitData(2)
   Store_Data(0,2)
   Store_Data(1,5)
   Store_Data(2,-100)
   Store_Data(3,11)
   Set_MValue(-100)
   Set_Miss(1)
   Regress(1,0)
   Put(h,"missing",{Set_Miss(),Set_MValue(),Set_MStyle(1),Ret_Slope(),Ret_YInter()})
   InitData(2)
   FOR n := 0 TO 2
      Store_Data(CToD("02/01/00")+n,1+5*n)
   NEXT
   Set_Miss(0)
   Regress(1,0)
   Poly_Fit(1,1,0)
   Put(h,"dates",{Store_Val(1,0),Store_Val(3,0),Ret_Slope(),Ret_YInter(),Ret_BCoef(0),Ret_BCoef(1)})
   InitData(2)
   Store_Data("West",1)
   Store_Data("East",6)
   Store_Data("West",11)
   Store_Data("South",16)
   Regress(1,0)
   Poly_Fit(1,1,0)
   Put(h,"labels",{Store_Val(1,0),Store_Val(3,0),Ret_Slope(),Ret_YInter(),Ret_BCoef(0),Ret_BCoef(1)})
   InitData(2)
   FOR n := 1 TO 4
      Store_Data(3,n)
   NEXT
   Poly_Fit(1,2,0)
   Put(h,"singular",{Ret_DF(),Ret_R2(),Ret_BCoef(0),Ret_BCoef(1),Ret_BCoef(2)})
   InitData(2)
   Store_Data(1,1)
   Store_Data(2,6)
   Store_Data(3,11)
   Set_XLog(1)
   Regress(1,0)
   Put(h,"log-regression",{Ret_Slope(),Ret_YInter(),Ret_R(),Ret_Coef()})
   SET SCOREBOARD OFF
   @ 0,0 GET degree PICTURE "@K 9" RANGE lower,upper
   KEYBOARD Chr(13)
   READ
   Put(h,"range-unchanged",{degree})
   @ 0,0 GET degree PICTURE "@K 9" RANGE lower,upper
   upper := 6
   KEYBOARD "176"
   READ
   Put(h,"range-edit",{degree})
   FClose(h)
   ErrorLevel(7)
RETURN

PROCEDURE Put(h,c,a)
   LOCAL n
   FOR n := 1 TO Len(a)
      IF ValType(a[n]) == "N"
         c += "/" + LTrim(Str(a[n],16,5))
      ELSE
         c += "/" + ValType(a[n])
      ENDIF
   NEXT
   FWrite(h,c+Chr(13)+Chr(10))
RETURN
