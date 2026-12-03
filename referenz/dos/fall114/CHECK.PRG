STATIC resultFile

PROCEDURE Main()
   LOCAL parent := ParentSc(), child := ChildSc()
   resultFile := FCreate("RESULT.TXT")
   ErrorBlock({|err| RecordProtectionError(err)})
   ErrorLevel(5)
   BEGIN SEQUENCE
      child:CallGuard(parent)
      FWrite(resultFile, "method returned")
   RECOVER
      FWrite(resultFile, "recovered")
   END SEQUENCE
   FClose(resultFile)
RETURN

EXIT PROCEDURE UnexpectedExit()
   LOCAL handle := FOpen("RESULT.TXT", 2)
   IF handle >= 0
      FSeek(handle, 0, 2)
      FWrite(handle, "exit procedure ran")
      FClose(handle)
   ENDIF
RETURN

STATIC FUNCTION RecordProtectionError(err)
   FWrite(resultFile, err:subsystem + "/" + LTrim(Str(err:subCode)) + "/" + ;
      err:operation + Chr(13) + Chr(10))
RETURN Break(err)

STATIC FUNCTION ParentSc()
   STATIC definition
   IF definition == NIL
      ChyClassDef("ParentSc")
      ChyInstName("STATE")
      ChyMessType("P")
      ChyMethod("GUARD", {|self| "guard"})
      definition := NewClassDef("ParentSc")
   ENDIF
RETURN NewObject(definition)

STATIC FUNCTION ChildSc()
   STATIC definition
   IF definition == NIL
      ChyClassDef("ChildSc")
      ChyInherit(ParentSc())
      ChyMethod("CALLGUARD", {|self, parent| parent:Guard()})
      definition := NewClassDef("ChildSc")
   ENDIF
RETURN NewObject(definition)
