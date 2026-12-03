#include "CLASS(Y).CH"
PROCEDURE Main()
   LOCAL h := FCreate("RESULT.TXT"), val := "AB", o, b, c, data := {"aa","bc","cc"}, pos := 1
   ErrorBlock({|err| Failed(h,err)})
   o := GetKid():New(1,2,{|v| IIf(v==NIL,val,val:=v)},"name","XX")
   o:tag := "tag"
   o:SetFocus()
   Out(h,"focus",o:hasFocus)
   Out(h,"buffer",o:buffer)
   o:Insert("Z")
   Out(h,"edited",o:buffer)
   Out(h,"before",o:VarGet())
   o:Assign()
   o:KillFocus()
   Out(h,"after",o:VarGet())
   Out(h,"unfocused",o:hasFocus)
   Out(h,"tag",o:tag)
   SET CONFIRM ON
   KEYBOARD "Y" + Chr(13)
   ReadModal({o})
   Out(h,"read-value",o:VarGet())
   Out(h,"read-tag",o:tag)
   b := MyBrowse():New(4,5,8,22)
   c := MyColumn():New("Item",{|| data[pos]})
   c:width := 7
   c:footing := "End"
   b:SkipBlock := {|delta| SkipAt(@pos, Len(data), delta)}
   b:GoTopBlock := {|| pos := 1}
   b:GoBottomBlock := {|| pos := Len(data)}
   Out(h,"column-result",ValType(b:AddColumn(c)))
   Out(h,"colcount",b:colCount)
   Out(h,"heading",b:GetColumn(1):Heading)
   Out(h,"width",b:GetColumn(1):Width)
   Out(h,"footing",b:GetColumn(1):Footing)
   Out(h,"force-result",ValType(b:ForceStable()))
   Out(h,"stable",b:stable)
   Out(h,"heading-drawn", "Item" $ ScreenText(4,5,4,22))
   Out(h,"first-row-drawn", "aa" $ ScreenText(5,5,5,22))
   Out(h,"footing-drawn", "End" $ ScreenText(8,5,8,22))
   b:Down()
   b:ForceStable()
   Out(h,"down",pos)
   b:GoBottom()
   b:ForceStable()
   Out(h,"bottom",pos)
   b:GoTop()
   b:ForceStable()
   Out(h,"top",pos)
   FClose(h)
   ErrorLevel(7)
RETURN
STATIC FUNCTION ScreenText(top,left,bottom,right)
   LOCAL screen := SaveScreen(top,left,bottom,right), i, text := ""
   FOR i := 1 TO Len(screen) STEP 2
      text += SubStr(screen,i,1)
   NEXT
RETURN text
STATIC FUNCTION SkipAt(pos, count, delta)
   LOCAL old := pos
   pos := Min(Max(pos + delta, 1), count)
RETURN pos - old
STATIC PROCEDURE Out(h, tag, value)
   DO CASE
   CASE ValType(value) == "N"
      value := LTrim(Str(value))
   CASE ValType(value) == "L"
      value := IIf(value,"T","F")
   ENDCASE
   FWrite(h,tag+"="+value+Chr(13)+Chr(10))
RETURN
STATIC PROCEDURE Failed(h,e)
   Out(h,"error",e:subsystem+"/"+LTrim(Str(e:subCode))+"/"+e:operation+"/"+e:description)
   FClose(h)
   ErrorLevel(7)
   QUIT
RETURN
CREATE CLASS GetKid FROM Get
EXPORT:
   VAR tag
END CLASS
CREATE CLASS MyBrowse FROM TBrowse
END CLASS
CREATE CLASS MyColumn FROM TBColumn
END CLASS
