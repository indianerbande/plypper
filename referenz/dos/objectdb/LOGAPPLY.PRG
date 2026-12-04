PROCEDURE Main()
LOCAL database := Db(), table
database:Define("Sample")
table := Table():New(database,"ITEMS","IT","Fixture",.T.)
Column():New(table,"CODE","C",5)
Column():New(table,"NOTES","VLF")
NtxIndex():New(table,"CODE",{"CODE"},,,.T.)
OdAddUser("FIXTURE","DEMO",0)
IF ! database:LogOn("FIXTURE","DEMO")
   ErrorLevel(1)
   RETURN
ENDIF
database:Open()
IF database:RecoverLog("LOG\OD000000.LOG") != 3
   ErrorLevel(2)
   RETURN
ENDIF
IF database:RecoverLog("LOG\OD000000.LOG") != 0
   ErrorLevel(3)
   RETURN
ENDIF
ErrorLevel(7)
RETURN
