PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), step, events, row, col, stamp
ChyDale_Mo()
MouInitial()
MouStart(127)
MouEvent(1)
FOR step := 1 TO 16
   DO CASE
   CASE step == 9
      MouEvent(0)
   CASE step == 10
      MouEvent(1)
   CASE step == 11
      MouStart(2)
   CASE step == 15
      MouStop()
   ENDCASE
   stamp := Str(step,2)
   WritePhase("MOUSE.GO",stamp)
   IF ! AwaitPhase(stamp)
      ErrorLevel(1)
      RETURN
   ENDIF
   events := ""
   DO WHILE MouNumEven() > 0
      events += " "+LTrim(Str(MouGetEven()))
   ENDDO
   MouGetPosi(@row,@col)
   FWrite(out,stamp+"|"+LTrim(Str(MouButtons()))+"|"+LTrim(Str(MouButtons(3)))+"|"+;
      LTrim(Str(MouRow()))+","+LTrim(Str(MouCol()))+"|"+LTrim(Str(row))+","+LTrim(Str(col))+"|"+events+Chr(13)+Chr(10))
NEXT
FClose(out)
ErrorLevel(7)
RETURN

STATIC PROCEDURE WritePhase(file,stamp)
LOCAL handle := FOpen(file,2)
FWrite(handle,stamp)
FClose(handle)
RETURN

STATIC FUNCTION AwaitPhase(stamp)
LOCAL i, handle, value
FOR i := 1 TO 100
   handle := FOpen("MOUSE.OK")
   value := Space(2)
   FRead(handle,@value,2)
   FClose(handle)
   IF value == stamp
      RETURN .T.
   ENDIF
   MouNumEven()
   Inkey(.04)
NEXT
RETURN .F.
