PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), database := Db(), table
database:Define("Sample",,"LOG",.F.,,NtxIndex())
table := Table():New(database,"ITEMS","IT","Fixture",.T.)
Column():New(table,"CODE","C",5)
NtxIndex():New(table,"CODE",{"CODE"},,,.T.)
OdAddUser("FIXTURE","DEMO",0)
IF ! database:LogOn("FIXTURE","DEMO")
   ErrorLevel(1)
   RETURN
ENDIF
database:Open()
IF ! table:Open()
   ErrorLevel(2)
   RETURN
ENDIF
database:Begin()
IF ! database:Tx() .OR. ! File("LOG\OD000000.LOG") .OR. ! File("LOG\OD000000.ODB")
   ErrorLevel(3)
   RETURN
ENDIF
FWrite(out,"OD000000.LOG"+Chr(13)+Chr(10)+"OD000000.ODB"+Chr(13)+Chr(10))
FClose(out)
ErrorLevel(7)
__Quit()
RETURN
