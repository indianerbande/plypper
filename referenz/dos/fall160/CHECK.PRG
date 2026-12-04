PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), frames := FCreate("MENUS.BIN")
LOCAL r := 2, c := 3, heading := "Parts", items := "One| |Three", start := 1
LOCAL pattern := "W+/B,G/N,N/R,GR+/B,R/G", palette, bg, result, keep := .F.
LOCAL direction := 1, animation := "GR+/BG, R/W", opt, row2 := 11, col2 := 8
LOCAL initial, col3, row3, restored, title3, text3, initial2, animate2, direction2
SetColor(pattern)
CLS
@ 3,4 SAY "Background under the menu"
@ 14,12 SAY "Background under animation"
bg := SaveScreen(0,0,24,79)
palette := pattern
LogV(h,"colors result",MenuColor(@palette))
LogV(h,"colors reference",palette)
LogV(h,"one pair",MenuColor("B/W"))
LogV(h,"empty slots",MenuColor("W+/B,,R/N,,GR/W"))
LogV(h,"no slash",MenuColor("GR+"))
LogV(h,"empty",MenuColor(""))
LogV(h,"initial colors",SetColor())
SetKey(-1,{|caller,line,reason| SnapMenu(h,frames,caller,line,reason)})
result := PopUp(@items,@r,@c,@keep,@heading,@start)
LogV(h,"selected",result)
LogV(h,"items",items)
LogV(h,"row",r)
LogV(h,"column",c)
LogV(h,"title",heading)
LogV(h,"restore",keep)
LogV(h,"start",start)
LogV(h,"cursor row",Row())
LogV(h,"cursor column",Col())
LogV(h,"after popup",SetColor())
FWrite(frames,SaveScreen(0,0,24,79))
opt := 2
result := PopUp2("Red|Blue",@row2,@col2,@direction,@animation,@keep,@opt)
LogV(h,"cancelled",result)
LogV(h,"second row",row2)
LogV(h,"second column",col2)
LogV(h,"direction",direction)
LogV(h,"animation",animation)
LogV(h,"second start",opt)
LogV(h,"second cursor row",Row())
LogV(h,"second cursor column",Col())
LogV(h,"after popup2",SetColor())
FWrite(frames,SaveScreen(0,0,24,79))
RestScreen(0,0,24,79,bg)
result := PopUp(@text3,@row3,@col3,@restored,@title3,@initial)
LogV(h,"default choice",result)
LogV(h,"default items",text3)
LogV(h,"default top",row3)
LogV(h,"default left",col3)
LogV(h,"default restore",restored)
LogV(h,"default title",title3)
LogV(h,"default initial",initial)
LogV(h,"background restored",bg==SaveScreen(0,0,24,79))
result := PopUp2(,,, @direction2,@animate2,,@initial2)
LogV(h,"second default choice",result)
LogV(h,"second default direction",direction2)
LogV(h,"second default color",animate2)
LogV(h,"second default initial",initial2)
LogV(h,"second background restored",bg==SaveScreen(0,0,24,79))
SetKey(-1,NIL)
FClose(frames)
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE SnapMenu(h,frames,caller,line,reason)
FWrite(frames,SaveScreen(0,0,24,79))
LogV(h,"capture caller",caller)
LogV(h,"capture line",line)
LogV(h,"capture reason",reason)
LogV(h,"capture row",Row())
LogV(h,"capture column",Col())
LogV(h,"capture style",SetCursor())
RETURN

STATIC PROCEDURE LogV(h,label,v)
LOCAL t := ValType(v), value := ""
DO CASE
CASE t=="C"
  value := v
CASE t=="N"
  value := LTrim(Str(v))
CASE t=="L"
  value := IIf(v,"T","F")
ENDCASE
FWrite(h,label+"="+t+":"+value+Chr(13)+Chr(10))
RETURN
