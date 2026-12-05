PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), n, spec := " W+/B* , R/G , , BG/BR,"
LOCAL saved := ErrorBlock({|err| Break(err)}), colors, screen
Probe(out,"foreground keeps spaces",{||GetClrFore(" W / G / B ")})
Probe(out,"background keeps suffix",{||GetClrBack(" W / G / B ")})
Probe(out,"foreground without separator",{||GetClrFore("R")})
Probe(out,"background without separator",{||GetClrBack("R")})
Probe(out,"empty sides",{||{GetClrFore("/B"),GetClrBack("R/")}})
Probe(out,"embedded NUL",{||{Len(GetClrFore(Chr(0)+"R/G")),Asc(GetClrFore(Chr(0)+"R/G"))}})
FOR n := 0 TO 6
   Probe(out,"position length and pair"+Str(n,2),{||{GetPairPos(spec,n),GetPairLen(spec,n),GetClrPair(spec,n)}})
NEXT
Probe(out,"leading and trailing empty pairs",{||{GetPairPos(",,W/N,",2),GetPairPos(",,W/N,",4),GetPairPos(",,W/N,",5)}})
Probe(out,"fractional and negative indices",{||{GetClrPair(spec,2.9),GetClrPair(spec,-1),GetPairPos("",1)}})
Probe(out,"replace middle",{||SetClrPair(spec,2,"N/W")})
Probe(out,"replace with empty string",{||SetClrPair(spec,4,"")})
Probe(out,"replace last empty pair",{||SetClrPair(spec,5,"R+*/B")})
Probe(out,"replace outside string",{||SetClrPair(spec,6,"N/W")})
Probe(out,"replace with embedded comma",{||SetClrPair(",,R/B",1,"W/N,B/G")})
Probe(out,"replace empty spec",{||SetClrPair("",1,"W/N")})
Probe(out,"pair wrong index",{||GetClrPair(spec,NIL)})
Probe(out,"pair wrong string",{||GetPairLen(NIL,1)})
Probe(out,"side wrong string",{||GetClrBack(NIL)})
Probe(out,"replacement wrong type",{||SetClrPair(spec,1,77)})
Probe(out,"merge defaults",{||ApplyDefault("/G,R/,/,,X/Y",1,2,"BG/RB","N/W",5)})
Probe(out,"merge whitespace and extra slash",{||ApplyDefau(" /,/ ,/B/N", "G/R", "G/R", "X/Y")})
Probe(out,"merge default without slash",{||ApplyDefault("R/,/B,/", "I", "I", "I")})
Probe(out,"merge default with comma",{||ApplyDefault(",,","R/G,B/W",2,3)})
Probe(out,"merge empty spec",{||ApplyDefault("",1)})
Probe(out,"merge too few pairs",{||ApplyDefault("R/B",1,2)})
Probe(out,"merge absent defaults",{||{ApplyDefault(),ApplyDefault(NIL),ApplyDefault(27)}})
Probe(out,"merge invalid numeric default",{||ApplyDefault("W/N",6)})
Probe(out,"merge too many defaults",{||ApplyDefault(Replicate(",",8),1,1,1,1,1,1,1,1,1)})
Probe(out,"merge invalid fallback",{||ApplyDefault("R/G",NIL)})
WidgetDefaults(out,"startup",",,,,,,,")
WidgetDefaults(out,"short","R/B,")
WidgetDefaults(out,"partial","X/Z,/B,R/, / , ,N/W, R+*/B,BR+*/W,")
SET COLOR TO "R/B,G/R,B/G,W+/N,W/N"
WidgetDefaults(out,"custom",",,,,,,,")
Probe(out,"custom numeric defaults",{||ApplyDefault(",,,,",1,2,3,4,5)})
SET COLOR TO "G+*/BR,N+/B,GR+/R,W/BR,BR+/G"
WidgetDefaults(out,"bright and blinking",",,,,,,,")
Probe(out,"canonical system color spelling",{||GetClrPair(SetColor(),1)})
Probe(out,"custom mixed",{||MenuDefColor(",/G,R/,,W/N,/,B/R,")})
colors := ButtnDefColor(",,,")
@ 3, 5 SAY "P" COLOR GetClrPair(colors,1)
@ 3, 6 SAY "Q" COLOR GetClrPair(colors,3)
screen := SaveScreen(3,5,3,6)
Probe(out,"screen glyph and attribute bytes",{||{Asc(SubStr(screen,1,1)),Asc(SubStr(screen,2,1)),Asc(SubStr(screen,3,1)),Asc(SubStr(screen,4,1))}})
SET COLOR TO "W/N,N/W,N/N,N/N,N/W"
WidgetDefaults(out,"reset",",,,,,,,")
SET COLOR TO "W/N,N/W,N/N,N/N,N/W,R/B"
WidgetDefaults(out,"extra palette pair",",,,,,,,")
Probe(out,"extra pair is outside numeric defaults",{||ApplyDefault("",6)})
SET COLOR TO "R/B,B/R"
Probe(out,"extra pair retained after shorter palette",{||GetClrPair(SetColor(),6)})
Probe(out,"fifth defaults independently of extra pair",{||ApplyDefault("",5)})
ErrorBlock(saved)
FClose(out)
ErrorLevel(7)
RETURN
STATIC PROCEDURE WidgetDefaults(out,label,spec)
Probe(out,label+" button",{||ButtnDefColor(spec)})
Probe(out,label+" checkbox",{||CheckDefColor(spec)})
Probe(out,label+" combo",{||ComboDefColor(spec)})
Probe(out,label+" listbox",{||ListBDefColor(spec)})
Probe(out,label+" menu",{||MenuDefColor(spec)})
Probe(out,label+" radio group",{||RadGrDefColor(spec)})
Probe(out,label+" radio button",{||RadItDefColor(spec)})
RETURN
STATIC PROCEDURE Probe(out,label,block)
LOCAL err, value
BEGIN SEQUENCE
   value := Eval(block)
   Emit(out,label,Describe(value))
RECOVER USING err
   Emit(out,label,"ERROR/"+err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+err:Operation)
END SEQUENCE
RETURN
STATIC FUNCTION Describe(value)
LOCAL kind := ValType(value), result := "", n
DO CASE
CASE kind == "C"
   result := value
CASE kind == "N"
   result := LTrim(Str(value,20))
CASE kind == "A"
   FOR n := 1 TO Len(value)
      result += "{"+Describe(value[n])+"}"
   NEXT
ENDCASE
RETURN kind+"/"+result
STATIC PROCEDURE Emit(out,label,value)
FWrite(out,label+"|"+value+Chr(13)+Chr(10))
RETURN
