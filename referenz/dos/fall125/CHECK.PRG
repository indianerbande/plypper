PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), n, r, v
   Put(h,"init",{Flip_Init(6000,10000),Flip_Init(6000),Ret_Bios(),GrMax_X(),GrMax_Y()})
   FOR n := 1 TO 9
      IF n <= 4 .OR. n == 9
         r := GraphMode(n)
         Put(h,"select-" + LTrim(Str(n)),{r,Ret_Bios(),GrMax_X(),GrMax_Y()})
         FScreen()
         Put(h,"active-" + LTrim(Str(n)),{Ret_Bios(),GrMax_X(),GrMax_Y()})
         FPSet(5,5,4)
         FPSet(6,5,3)
         Put(h,"color-" + LTrim(Str(n)),{FPoint(5,5),FPoint(6,5)})
         TextMode()
      ENDIF
   NEXT
   GraphMode(4)
   FScreen()
   FLine(10,10,14,12,6)
   Put(h,"line",{FPoint(10,10),FPoint(11,10),FPoint(11,11),FPoint(12,11),FPoint(13,11),FPoint(13,12),FPoint(14,12)})
   Put(h,"xor",{Set_Xor(),Set_Xor(1),Set_Xor()})
   FLine(10,10,14,12,3)
   Put(h,"xor-line",{FPoint(10,10),FPoint(11,10),FPoint(11,11),FPoint(14,12)})
   FPSet(10,10,7)
   Put(h,"xor-pixel",{FPoint(10,10),Set_Xor(0),Set_Xor()})
   FLine(14,22,10,20,6)
   Put(h,"reverse",{FPoint(11,20),FPoint(11,21),FPoint(13,21),FPoint(13,22)})
   CLS_Screen(2)
   Put(h,"clear",{FPoint(0,0),FPoint(639,479)})
   FBox(20,20,28,28,5)
   FillArea(21,21,7,5,1)
   Put(h,"fill",{FPoint(19,22),FPoint(20,22),FPoint(21,21),FPoint(27,27)})
   PaintArea(22,22,9,5)
   Put(h,"paint",{FPoint(19,22),FPoint(20,22),FPoint(21,21),FPoint(27,27)})
   FCircle(50,40,4,8)
   Put(h,"circle",{FPoint(50,36),FPoint(54,40),FPoint(53,42),FPoint(53,43),FPoint(43,40)})
   FOval(70,50,5,3,9)
   Put(h,"oval",{FPoint(70,47),FPoint(75,50),FPoint(74,49),FPoint(74,48)})
   PLine(80,60,8,900,8)
   Put(h,"polar",{FPoint(80,52),FPoint(80,68),FPoint(88,60)})
   Put(h,"pal",{Set_Pal(0),Set_Pal(4),Set_Pal(4,11),Set_Pal(4),Set_Pal(0,3)})
   CLS_Screen()
   FPSet(1,1,4)
   Put(h,"palette-drawing",{FPoint(0,0),FPoint(1,1)})
   FScreen()
   Put(h,"reopen",{FPoint(0,0),FPoint(1,1)})
   r := GraphMode(1)
   FScreen()
   Put(h,"mode-pending",{r,Ret_Bios(),GrMax_X(),FPoint(1,1)})
   Put(h,"mode-invalid",{GraphMode(99),Ret_Bios()})
   CLS_Screen(2)
   v := View_Open(19,30,30,44,3,1)
   Put(h,"viewport",{v,View_Curr(),View_Wide(),View_High(),View_XMin(),View_YMin()})
   Put(h,"view-clipping",{FPoint(0,0),FPoint(7,14),FPoint(8,15),In_View(v,24,30),In_View(v,19,30)})
   Set_World(16,30,4,26,1,-1)
   Put(h,"world",{ATX(0,0),ATX(4,0),ATX(8,0),ATY(0,0),ATY(4,0),ATY(8,0),ATY(30,0)})
   Put(h,"coordinates",{ATX(100,2),ATY(100,2),Wld_XScale(),Wld_YScale(),Wld_XOrg(),Wld_YOrg()})
   FPSet(1,1,9)
   Put(h,"swap",{View_Swap(0,0),View_Curr(),FPoint(24,30),FPoint(25,31)})
   View_Close(v,1)
   Put(h,"restore",{View_Curr(),FPoint(24,30),FPoint(25,31)})
   TextMode()
   FScreen()
   Put(h,"mode-applied",{Ret_Bios(),GrMax_X(),GrMax_Y(),FPoint(1,1)})
   Patterns(h)
   Pictures(h)
   TextMode()
   Chart(h)
   FClose(h)
   ErrorLevel(7)
RETURN

PROCEDURE Patterns(h)
   LOCAL n, r, x, y, a
   FOR n := 0 TO 10
      CLS_Screen(3)
      Pat_SetFil(n)
      FBox(7,7,16,16,7)
      a := {}
      FOR y := 8 TO 15
         r := 0
         FOR x := 8 TO 15
            IF FPoint(x,y) == 7
               r += 2^(15-x)
            ENDIF
         NEXT
         AAdd(a,r)
      NEXT
      Put(h,"fill"+LTrim(Str(n)),a)
      Pat_SetLin(n)
      FLine(6,5,21,5,5)
      r := 0
      FOR x := 6 TO 21
         IF FPoint(x,5) == 5
            r += 2^(21-x)
         ENDIF
      NEXT
      Put(h,"line"+LTrim(Str(n)),{r})
   NEXT
   Pat_SetLin(0)
   Pat_SetFil(1)
   FPOLY_LINE(40,40,{0,0,10,0,5,10,0,0},5)
   FPOLY_LINE(80,40,{0,0,10,0,5,10},4)
   Put(h,"poly",{FPoint(43,42),FPoint(45,50),FPoint(83,42),FPoint(81,42),FPoint(85,50)})
RETURN

PROCEDURE Pictures(h)
   CLS_Screen()
   FPSet(8,10,9)
   FPSet(12,10,4)
   FPSet(8,11,7)
   PIC_GET(8,10,15,12)
   CLS_Screen(2)
   PIC_PUT(24,23,1)
   Put(h,"picture",{FPoint(23,23),FPoint(24,23),FPoint(28,23),FPoint(24,24),FPoint(31,25),FPoint(32,25),FPoint(24,26)})
   PIC_PUT(30,40,2)
   PIC_PUT(40,40,3)
   PIC_PUT(50,40,4)
   PIC_PUT(60,40,5)
   Put(h,"picture-ops",{FPoint(30,40),FPoint(40,40),FPoint(50,40),FPoint(60,40)})
   PIC_FREE()
RETURN

PROCEDURE Chart(h)
   LOCAL result := InitData(3)
   FWrite(h,"initdata=" + ValType(result) + Chr(13) + Chr(10))
   Put(h,"insert",{Store_Data(10,4,2),Store_Data(20,8,7),Ret_Count()})
   Put(h,"read",{Store_Val(1,0),Store_Val(1,1),Store_Val(1,2),Store_Val(2,0),Store_Val(2,1),Store_Val(2,2)})
   Put(h,"update",{Store_Val(2,2,-4),Store_Val(2,2),Ret_Count()})
   Put(h,"types",{Set_Type(0),Set_Type(1),Set_Type(1,1),Set_Type(2),Set_Type(2,5)})
   Put(h,"colors",{Set_Color(1),Set_Color(2),Set_Color(1,3)})
   Auto_Scale(0)
   Put(h,"totals",{Ret_Total(0),Ret_Total(1),Ret_Total(2)})
   Put(h,"scales",{Ret_XLow(),Ret_XUp(),Ret_YLow(),Ret_YUp()})
   GraphMode(4)
   Plot()
   Put(h,"plot",{Ret_Bios(),GrMax_X(),GrMax_Y()})
   TextMode()
RETURN

PROCEDURE Put(h,c,a)
   LOCAL n, s := c + "="
   FOR n := 1 TO Len(a)
      s += LTrim(Str(a[n],12,0)) + IIf(n < Len(a),"/","")
   NEXT
   FWrite(h,s+Chr(13)+Chr(10))
RETURN
