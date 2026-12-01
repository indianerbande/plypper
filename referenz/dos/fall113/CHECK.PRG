STATIC hLog
PROCEDURE Main
   LOCAL n
   hLog := FCreate("RESULT.TXT")
   DbCreate("T", {{"QTY","N",4,0}})
   USE T
   FOR n := 1 TO 5
      APPEND BLANK
      REPLACE QTY WITH 10-n
   NEXT
   INDEX ON QTY TO ONE EVAL Trace("index") EVERY 2
   REINDEX EVAL Trace("reindex") EVERY 2
   FClose(hLog)
   ErrorLevel(7)
   RETURN

STATIC FUNCTION Trace(cName)
   FWrite(hLog, cName + " " + LTrim(Str(RecNo())) + "=" + LTrim(Str(QTY,4)) + Chr(13)+Chr(10))
   RETURN .T.
