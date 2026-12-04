#include "set.ch"
PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), frames := FCreate("SCORE.BIN"), i, item
LOCAL GetList := {}
MEMVAR ScoreFile
PRIVATE ScoreFile := frames
SetColor("N/W")
FOR i := 1 TO 3
   Set(_SET_SCOREBOARD,i!=1)
   Set(_SET_INSERT,i==3)
   Set(_SET_CONFIRM,.T.)
   item := "OK  "
   CLS
   @ 0,58 SAY "XXXXXXXXXX" COLOR "R/G"
   @ 6,5 GET item VALID CaptureScore()
   Keyboard "X"+Chr(13)
   READ
   FWrite(out,item+Chr(13)+Chr(10))
NEXT
FClose(out)
FClose(frames)
ErrorLevel(7)
RETURN

STATIC FUNCTION CaptureScore()
MEMVAR ScoreFile
FWrite(ScoreFile,SaveScreen(0,55,0,70))
FWrite(ScoreFile,SaveScreen(6,4,6,18))
RETURN .T.

FUNCTION SwitchColor(c)
RETURN Token(c,"/",2)+"/"+Token(c,"/",1)
FUNCTION SVFunc()
RETURN NIL
FUNCTION SVAlias()
RETURN NIL
