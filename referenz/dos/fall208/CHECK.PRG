PROCEDURE Main(role)
LOCAL db := Dbf(), out, locked
ErrorBlock({|err| Break(err)})
db:aIndex := {}
IF role == NIL
   DbCreate("ITEMS",{{"CODE","C",8,0}})
   db:Init("ITEMS")
   db:Append()
   db:FieldPut(1,"ALFA")
   db:Append()
   db:FieldPut(1,"BETA")
   db:IndexCreate("ITEMS","CODE",{||ITEMS->CODE},.F.)
   db:Commit()
   FClose(FCreate("RESULT.TXT"))
   ErrorLevel(7)
   RETURN
ENDIF
db:Init("ITEMS",,.F.)
db:IndexAdd("ITEMS")
db:IndexOpen()
db:IndexOrder(1)
out := FCreate(role+".TXT")
Report(out,"shared",{db:lOpen,db:lExclusive,db:nOrder,RTrim(db:FieldGet(1))})
IF role == "OWNER"
   TRYLOCK(db)
   Report(out,"owner record",{db:lRecLocked})
   Flag("OWNER",1)
   IF ! Await("PEER",1)
      ErrorLevel(1)
      RETURN
   ENDIF
   Report(out,"owner write",{db:FieldPut(1,"DELTA"),ValType(db:Commit()),ValType(db:Unlock())})
   Flag("OWNER",2)
   IF ! Await("PEER",2)
      ErrorLevel(2)
      RETURN
   ENDIF
   db:GoTo(2)
   db:Reread()
   Report(out,"owner refresh",{RTrim(db:FieldGet(1))})
   db:Seek("GAMMA")
   Report(out,"owner seek",{db:Found(),db:RecNo()})
ELSE
   IF ! Await("OWNER",1)
      ErrorLevel(3)
      RETURN
   ENDIF
   TRYLOCK(db)
   Report(out,"peer busy",{db:lRecLocked,db:LockTable(),db:lFileLocked})
   db:GoTo(2)
   TRYLOCK(db)
   locked := db:lRecLocked
   Report(out,"peer record",{locked})
   IF locked
      Report(out,"peer write",{db:FieldPut(1,"GAMMA"),ValType(db:Commit())})
   ENDIF
   db:Unlock()
   Flag("PEER",1)
   IF ! Await("OWNER",2)
      ErrorLevel(4)
      RETURN
   ENDIF
   db:GoTo(1)
   db:Reread()
   db:Seek("DELTA")
   Report(out,"peer refresh",{RTrim(db:FieldGet(1)),db:Found(),db:RecNo()})
   Report(out,"peer table",{db:LockTable(),db:lFileLocked})
   db:Unlock()
   Flag("PEER",2)
ENDIF
FClose(out)
ErrorLevel(7)
RETURN

STATIC PROCEDURE TryLock(db)
LOCAL err
BEGIN SEQUENCE
   db:LockRecord()
RECOVER USING err
   IF err:Operation != "LLOCKED"
      BREAK err
   ENDIF
END SEQUENCE
RETURN

STATIC PROCEDURE Flag(name,step)
LOCAL handle := FOpen(name+".FLG",2)
FWrite(handle,Str(step,1))
FClose(handle)
RETURN

STATIC FUNCTION Await(name,step)
LOCAL i, handle, value
FOR i := 1 TO 240
   handle := FOpen(name+".FLG")
   value := Space(1)
   FRead(handle,@value,1)
   FClose(handle)
   IF Val(value) >= step
      RETURN .T.
   ENDIF
   Inkey(.05)
NEXT
RETURN .F.

STATIC PROCEDURE Report(out,label,values)
LOCAL i,value
FOR i := 1 TO Len(values)
   value := values[i]
   DO CASE
   CASE ValType(value) == "L"
      value := IIf(value,"T","F")
   CASE ValType(value) == "N"
      value := LTrim(Str(value))
   ENDCASE
   label += "|"+RTrim(value)
NEXT
FWrite(out,label+Chr(13)+Chr(10))
RETURN
