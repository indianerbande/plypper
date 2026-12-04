PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT")
DbUseArea(.T.,,"ITEMS","SEED",.F.,.T.)
SET DELETED ON
SET INDEX TO ITEMS.K02
DbGoTop()
DO WHILE ! Eof()
   FWrite(out,FieldGet(1)+Chr(13)+Chr(10))
   DbSkip(1)
ENDDO
IF ! DbSeek("OLD") .OR. ! (FieldGet(2) == Replicate("old memo ",90))
   ErrorLevel(1)
   RETURN
ENDIF
FWrite(out,"MEMO "+LTrim(Str(Len(FieldGet(2))))+Chr(13)+Chr(10))
IF DbSeek("NEW") .OR. DbSeek("ADDED")
   ErrorLevel(3)
   RETURN
ENDIF
SET DELETED OFF
SET INDEX TO ITEMS.K01
DbGoTop()
IF ! Deleted() .OR. RecNo() != 4
   ErrorLevel(2)
   RETURN
ENDIF
FWrite(out,"DELETED "+FieldGet(1)+Chr(13)+Chr(10))
FClose(out)
DbCloseArea()
ErrorLevel(7)
RETURN
