PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), f
LOCAL names := {"untouched 1","untouched 2"}, sizes := {-1,-2}
LOCAL dates := {NIL}, times := {NIL}, attrs := {NIL}, emptyArray := {}
ErrorBlock({|err| Fail(out,err)})
Report(out,"DEFPATH initial",DefPath())
Report(out,"makedir",MakeDir("DATA"))
Report(out,"makedir existing",MakeDir("DATA"))
Report(out,"makedir missing parent",MakeDir("BAD\DATA"))
f := FCreate("DATA\ONE.DAT")
FWrite(f,"abc")
FClose(f)
f := FOpen("DATA\ONE.DAT")
Report(out,"FOPEN path",FReadStr(f,3))
FClose(f)
Report(out,"ADIR count",ADir("DATA\*.DAT"))
Report(out,"ADIR fill",ADir("DATA\ONE.DAT",names,sizes,dates,times,attrs))
Report(out,"name and tail",names[1]+"/"+names[2])
Report(out,"size and tail",LTrim(Str(sizes[1]))+"/"+LTrim(Str(sizes[2])))
Report(out,"date and time",ValType(dates[1])+"/"+LTrim(Str(Len(times[1]))))
Report(out,"attr",attrs[1])
Report(out,"ADIR empty array",ADir("DATA\ONE.DAT",emptyArray))
Report(out,"empty target length",Len(emptyArray))
SET DEFAULT TO DATA
Report(out,"DEFPATH default",DefPath())
Report(out,"ADIR default",ADir("ONE.DAT"))
SET DEFAULT TO
Report(out,"DEFPATH reset",DefPath())
FClose(out)
ErrorLevel(7)
RETURN
STATIC PROCEDURE Report(out,label,value)
FWrite(out,label+"|"+IIf(ValType(value)=="C",value,LTrim(Str(value)))+Chr(13)+Chr(10))
RETURN
STATIC PROCEDURE Fail(out,err)
FWrite(out,"ERROR|"+err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+err:Operation+Chr(13)+Chr(10))
FClose(out)
ErrorLevel(1)
QUIT
RETURN
