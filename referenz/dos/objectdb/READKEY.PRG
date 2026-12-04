PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), i, key
LOCAL files := {"ITEMS.K02","ITEMS.K03","ITEMS.K04","ITEMS.K05","ITEMS.K06","ITEMS.K07"}
SET DELETED OFF
IF File("ITEMS.K01")
   AAdd(files,"ITEMS.K01")
ENDIF
FOR i := 1 TO Len(files)
   key := files[i]
   DbUseArea(.T.,,"ITEMS","SEED",.F.,.T.)
   SET INDEX TO (key)
   DbGoTop()
   DO WHILE ! EOF()
      FWrite(out,key+" "+LTrim(Str(RecNo()))+" "+IndexKey(1)+Chr(13)+Chr(10))
      DbSkip(1)
   ENDDO
   DbCloseArea()
NEXT
FClose(out)
ErrorLevel(7)
RETURN
