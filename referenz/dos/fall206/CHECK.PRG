PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), frames := FCreate("SCREEN.BIN")
LOCAL bar,outer,inner,peer,p,action,calls := ""
SetColor("G/R,W+/B")
CLS
bar := MenuBarNew(5)
outer := MenuBoxNew(6,2,10,26)
inner := MenuBoxNew(7,12,10,26)

p := BoxPromptN("Deep","D",{||Sample(out,bar,outer)},"d")
p:SetAction({||calls += "D"})
inner:AddPrompt(p)
p := BoxPromptN("First","F",{||.T.},"f")
p:SetAction(inner)
outer:AddPrompt(p)
outer:AddLine("-")
p := BoxPromptN("Second","S",{||.T.},"s")
p:SetAction({||calls += "S"})
outer:AddPrompt(p)
p := BarPromptN(2,"One","O")
p:SetAction(outer)
bar:AddPrompt(p)
peer := MenuBoxNew(6,30,10,42)
p := BoxPromptN("Third","T",{||.T.},"t")
p:SetAction({||calls += "T"})
peer:AddPrompt(p)
p := BarPromptN(11,"Two","T")
p:SetAction(peer)
bar:AddPrompt(p)

Emit(out,"parents",{outer:Parent:ClassName(),inner:Parent:ClassName()})
FWrite(frames,SaveScreen(0,0,24,79))

action := bar:Execute()
Emit(out,"deep",{ValType(action),bar:Current,bar:Level,ValType(bar:Controller),LastKey(),calls})
Emit(out,"action",{Eval(action),calls})
FWrite(frames,SaveScreen(0,0,24,79))

action := bar:Execute()
Emit(out,"outer",{ValType(action),bar:Current,outer:Current,bar:Level,ValType(bar:Controller),LastKey(),calls})
Emit(out,"action",{Eval(action),calls})
FWrite(frames,SaveScreen(0,0,24,79))

action := bar:Execute()
Emit(out,"cancel",{ValType(action),bar:Current,bar:Level,ValType(bar:Controller),LastKey(),Eval(action),calls})
FWrite(frames,SaveScreen(0,0,24,79))

action := bar:Execute()
Emit(out,"arrow",{ValType(action),bar:Current,outer:Current,LastKey(),calls})
Emit(out,"action",{Eval(action),calls})
FWrite(frames,SaveScreen(0,0,24,79))

action := bar:Execute()
Emit(out,"switch",{ValType(action),bar:Current,peer:Current,bar:Level,ValType(bar:Controller),LastKey(),calls})
Emit(out,"action",{Eval(action),calls})
FWrite(frames,SaveScreen(0,0,24,79))
FClose(out)
FClose(frames)
ErrorLevel(7)
RETURN

STATIC FUNCTION Sample(out,bar,outer)
Emit(out,"opening",{bar:Current,bar:Level,bar:Controller:ClassName(),outer:Current})
RETURN .T.

STATIC PROCEDURE Emit(out,label,values)
LOCAL value,text,kind,i
FOR i := 1 TO Len(values)
   value := values[i]
   kind := ValType(value)
   text := ""
   DO CASE
   CASE kind == "C"
      text := value
   CASE kind == "N"
      text := LTrim(Str(value))
   ENDCASE
   FWrite(out,label+"="+kind+":"+text+Chr(13)+Chr(10))
NEXT
RETURN
