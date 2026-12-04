PROCEDURE Main()
LOCAL database := Db(), table
database:Define("Sample",,"LOG")
table := Table():New(database,"ITEMS","IT","Fixture",.T.)
Column():New(table,"CODE","C",5)
Column():New(table,"NOTES","VLF")
NtxIndex():New(table,"CODE",{"CODE"},,,.T.)
// The original writer assigned OD000000 to FIXTURE, the second user.
IF ! database:LogOn("OTHER","DEMO")
   ErrorLevel(1)
   RETURN
ENDIF
database:LogOff()
IF database:LogOn("FIXTURE","WRONG")
   ErrorLevel(2)
   RETURN
ENDIF
IF ! database:LogOn("FIXTURE","DEMO") .OR. table:Status() .OR. database:Tx()
   ErrorLevel(3)
   RETURN
ENDIF
database:LogOff()
ErrorLevel(7)
RETURN
