PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), n, a := Array(11), d := Array(2), m := Array(2)
   Flip_Init(6000)
   FScreen()
   Hot_View(0)
   Put(h,"setup",{Cad_Setup(3),Cad_Setup(11),Cad_Setup(17),Cad_Setup(18),Cad_Setup(19)})
   Cad_Setup(17,0)
   Put(h,"layers",{Layer_Open(11),Layer_Open(12),Layer_Curr(1),Layer_Num(),Layer_Cnt(3)})
   n:=Obj_Add(3,-1,0,1,{10,9,2,20,19,1},"Line",0)
   Put(h,"line",{n,Obj_Find(1),Obj_ArrSiz(),Obj_ArrPnt(a)})
   Put(h,"points",a)
   n:=Obj_Add(1,6,2,3,{30,30,2,40,40,1},"Box",0)
   n:=Obj_Find(2)
   Put(h,"mark",{Obj_Edit(4,.F.,.F.,.F.,.F.,1),Hot_Marked(),Hot_Color()})
   Put(h,"info",{Layer_Info(1,d,m),d[1],d[2],m[1],m[2]})
   n:=Ms_Reset()
   Mov_To_Pnt(20,19)
   Put(h,"endpoint",{Obj_HotPnt(),Hot_Number(),Hot_Layer(),Hot_Seq(),Hot_X(),Hot_Y()})
   n:=Obj_Find(1)
   Obj_To_Buf(0)
   Obj_Fr_Buf(1)
   Put(h,"buffer",{Layer_Cnt(0),Layer_Cnt(1),Obj_Copy(1,1,2,0,60,70),Layer_Cnt(2)})
   n:=Obj_Find(1,2)
   Obj_ArrPnt(a)
   Put(h,"lookup-layer-arg",a)
   Mov_To_Pnt(60,70)
   Put(h,"copied",{Obj_HotPnt(),Hot_Layer(),Hot_Color(),Hot_X(),Hot_Y()})
   Put(h,"delete",{Obj_Delete(0),Layer_Cnt(1),Layer_Cnt(2)})
   CheckFile(h,"FROMDOS.CAD")
   CheckFile(h,"FROMHOST.CAD")
   TextMode()
   FClose(h)
   ErrorLevel(7)
RETURN
PROCEDURE CheckFile(h,c)
   LOCAL a := Array(39), n
   Put(h,c,{Objs_Read(c),Layer_Cnt(1),Obj_Find(1,1),Hot_Marked(),Obj_ArrSiz()})
   n:=Obj_ArrPnt(a)
   Put(h,"components",a)
   Put(h,"group",{n,Obj_Edit(4,.F.,.F.,.F.,.F.,1)})
   Mark_Break()
   Put(h,"break",{Layer_Cnt(1),Obj_Find(2,1),Obj_ArrSiz()})
   n:=Obj_Delete(0)
RETURN
PROCEDURE Put(h,c,a)
   LOCAL n
   FOR n:=1 TO Len(a)
      IF ValType(a[n])=="N"
         c+="/"+LTrim(Str(a[n],12,1))
      ELSEIF ValType(a[n])=="C"
         c+="/"+a[n]
      ELSE
         c+="/"+ValType(a[n])
      ENDIF
   NEXT
   FWrite(h,c+Chr(13)+Chr(10))
RETURN
