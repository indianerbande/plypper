PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT")
Emit(h,"fact zero",Fact(0))
Emit(h,"fact one",Fact(1))
Emit(h,"fact five",Fact(5))
Emit(h,"fact fractional",Fact(5.9))
Emit(h,"fact negative",Fact(-1))
Emit(h,"fact missing",Fact())
Emit(h,"fact wrong type",Fact("4"))
Emit(h,"fact 13",Fact(13))
Emit(h,"fact 21",Fact(21))
Emit(h,"fv deposits",FV(150,.005,36))
Emit(h,"fv zero rate",FV(150,0,36))
Emit(h,"fv negative",FV(150,-.01,12))
Emit(h,"fv fractional terms",FV(150,.01,2.5))
Emit(h,"fv wrong type",FV("150",.01,12))
Emit(h,"pv loan",PV(175,.095/12,24))
Emit(h,"pv zero rate",PV(175,0,24))
Emit(h,"pv negative",PV(175,-.01,24))
Emit(h,"payment loan",Payment(2000,.1/12,24))
Emit(h,"payment zero rate",Payment(2000,0,24))
Emit(h,"payment negative",Payment(2000,-.01,24))
Emit(h,"periods loan",Periods(4000,200,.095/12))
Emit(h,"periods zero rate",Periods(100,23,0))
Emit(h,"periods below interest",Periods(4000,10,.01))
Emit(h,"rate loan",Rate(2500,86.67,36))
Emit(h,"rate zero",Rate(1000,100,10))
Emit(h,"rate max overflow",Rate(1000,2,1021))
Emit(h,"rate wrong type",Rate("1000",2,10))
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h,k,v)
LOCAL t:=ValType(v), s:=""
DO CASE
CASE t=="N"
 s:=LTrim(Str(v,22,8))
CASE t=="C"
 s:=v
CASE t=="L"
 s:=IIf(v,"yes","no")
ENDCASE
FWrite(h,k+"="+t+":"+s+Chr(13)+Chr(10))
RETURN
