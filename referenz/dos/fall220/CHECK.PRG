REQUEST DBFNTX
PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT")
ErrorBlock({|err| Break(err)})
Probe(out,"empty ATAIL",{||ATail({})})
Probe(out,"numeric ATAIL",{||ATail({5,7,9})})
Probe(out,"wrong ATAIL",{||ATail("abc")})
Probe(out,"DBTABLEEXT closed",{||DbTableExt()})
Probe(out,"HEADER closed",{||Header()})
Probe(out,"RECSIZE closed",{||RecSize()})
Probe(out,"LUPDATE closed",{||Empty(LUpdate())})
DbCreate("META",{{"NAME","C",8,0},{"COUNT","N",5,0},{"NOTE","M",10,0}})
USE META EXCLUSIVE
APPEND BLANK
APPEND BLANK
APPEND BLANK
CLOSE DATABASES
USE META SHARED
Probe(out,"DBTABLEEXT open",{||DbTableExt()})
Probe(out,"HEADER open",{||Header()})
Probe(out,"RECSIZE open",{||RecSize()})
Probe(out,"LUPDATE century",{||Year(LUpdate()) - Year(Date())})
Probe(out,"LUPDATE month and day",{||Month(LUpdate())==Month(Date()) .AND. Day(LUpdate())==Day(Date())})
Probe(out,"locked initial",{||Len(DbRLockList())})
Probe(out,"lock three",{||DbRLock(3)})
Probe(out,"lock one",{||DbRLock(1)})
Probe(out,"locked order",{||DbRLockList()})
Probe(out,"unlock three",{||DbRUnlock(3)})
Probe(out,"locked remaining",{||DbRLockList()})
DbUnlock()
Probe(out,"after DBUNLOCK",{||DbRLockList()})
Probe(out,"lock all",{||FLock()})
Probe(out,"locked with FLOCK",{||DbRLockList()})
DbUnlock()
CLOSE DATABASES
FClose(out)
ErrorLevel(7)
RETURN
STATIC PROCEDURE Probe(out,label,block)
LOCAL err,value
BEGIN SEQUENCE
   value := Eval(block)
   WriteLine(out,label,Describe(value))
RECOVER USING err
   WriteLine(out,label,"ERROR/"+err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+err:Operation)
END SEQUENCE
RETURN
STATIC FUNCTION Describe(value)
LOCAL kind:=ValType(value), text:="", i
DO CASE
CASE kind == "C"
   text := value
CASE kind == "N"
   text := LTrim(Str(value))
CASE kind == "L"
   text := IIf(value,"T","F")
CASE kind == "A"
   FOR i:=1 TO Len(value)
      text += "{"+Describe(value[i])+"}"
   NEXT
ENDCASE
RETURN kind+"/"+text
STATIC PROCEDURE WriteLine(out,label,text)
FWrite(out,label+"|"+text+Chr(13)+Chr(10))
RETURN
