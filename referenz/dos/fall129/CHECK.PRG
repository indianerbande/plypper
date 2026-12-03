PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), m,n,b,c
   Flip_Init(6000)
   FScreen()
   m := Menu_Open(1,2,0,1,1,3,1)
   n := Menu_Open(1,2,0,0,0,0,0)
   b := Menu_Item(m,2,3,97,0,"Alpha",1,0)
   c := Button_Add(m,40,50,59,69,98,0)
   Put(h,"menu",{m,n,b,c,Button_Cnt(m),Button_Cur(m),Is_Menu_On(m)})
   Menu_Wake(m)
   Put(h,"wake",{Button_Hot(45,55),Is_Menu_On(m),Button_Cur(m)})
   Button_Edt(m,2,1,.F.)
   Put(h,"disabled",{Button_Hot(45,55),Button_Cnt(m)})
   Button_Edt(m,2,0,.F.)
   Menu_Edit(m,0,0)
   Put(h,"edit",{Is_Menu_On(m)})
   Menu_Edit(m,1,1)
   Put(h,"reactivate",{Button_Hot(45,55),Is_Menu_On(m)})
   Menu_Sleep(m)
   Put(h,"sleep",{Is_Menu_On(m),Button_Hot(45,55)})
   Put(h,"clear",{Clr_Button(m,1),Button_Cnt(m),Clr_Menu(m),Clr_All()})
   TextMode()
   FClose(h)
   ErrorLevel(7)
RETURN
PROCEDURE Put(h,c,a)
   LOCAL n
   FOR n:=1 TO Len(a)
      IF ValType(a[n]) == "N"
         c += "/" + LTrim(Str(a[n],12,0))
      ELSE
         c += "/" + ValType(a[n])
      ENDIF
   NEXT
   FWrite(h,c+Chr(13)+Chr(10))
RETURN
