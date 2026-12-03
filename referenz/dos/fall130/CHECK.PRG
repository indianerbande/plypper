PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), n
   Flip_Init(6000)
   InitData(2)
   Store_Data(0,2)
   Store_Data(1,5)
   Store_Data(2,8)
   Store_Data(3,11)
   n:=REGRESS(1,0)
   Put(h,"result",{n,Ret_Slope(),Ret_YInter(),Ret_R(),Ret_Coef()})
   n:=Sci_Not(12345)
   Put(h,"scientific",{n,Ret_Expon()})
   n:=Sci_Not(-0.027)
   Put(h,"small-negative",{n,Ret_Expon()})
   FClose(h)
   ErrorLevel(7)
RETURN
PROCEDURE Put(h,c,a)
   LOCAL n
   FOR n:=1 TO Len(a)
      IF ValType(a[n])=="N"
         c+="/"+LTrim(Str(a[n],16,5))
      ELSE
         c+="/"+ValType(a[n])
      ENDIF
   NEXT
   FWrite(h,c+Chr(13)+Chr(10))
RETURN
