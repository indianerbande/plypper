#include "CLASS(Y).CH"
PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), obj := WorkPack():WithRate(6)
   FWrite(h,"delegation="+LTrim(Str(obj:Calculate(7)))+Chr(13)+Chr(10))
   FWrite(h,"sender-restored="+ValType(Sender())+Chr(13)+Chr(10))
   FClose(h)
   ErrorLevel(7)
RETURN
CREATE CLASS WorkPack
   VAR worker, rate
EXPORT:
   METHOD WithRate CTOR
   METHOD RateVal ACCESS
   MESSAGE Calculate TO worker
END CLASS
METHOD WithRate(rate)
   ::rate := rate
   ::worker := Worker():New()
RETURN Self
METHOD RateVal()
RETURN ::rate
CREATE CLASS Worker
   MESSAGE Current IS RateVal TO SENDER
EXPORT:
   METHOD Calculate
END CLASS
METHOD Calculate(value)
RETURN value * ::Current() + Sender():RateVal()
