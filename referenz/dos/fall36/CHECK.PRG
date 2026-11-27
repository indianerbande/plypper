PROCEDURE Main
   LOCAL handle := FCreate("RESULT.TXT"), x := "initial", old := ErrorBlock(), zero := 0
   BEGIN SEQUENCE
      BREAK "local"
      Emit(handle, "skipped", "-")
   RECOVER USING x
      Emit(handle, "local", x)
   END SEQUENCE
   BEGIN SEQUENCE
      FROMCALL()
      Emit(handle, "skipped", "-")
   RECOVER USING x
      Emit(handle, "routine", x)
   END
   BEGIN SEQUENCE
      BEGIN SEQUENCE
         Eval({|| Break(17)})
      RECOVER USING x
         Emit(handle, "inner", Str(x, 2))
         BREAK "bubbled"
      END SEQUENCE
   RECOVER USING x
      Emit(handle, "outer", x)
   END SEQUENCE
   BEGIN SEQUENCE
      BREAK
      Emit(handle, "skipped", "-")
   END
   BEGIN SEQUENCE
      Emit(handle, "body no break", x)
   RECOVER USING x
      Emit(handle, "unexpected recover", "-")
   END
   ErrorBlock({|e| Break(e)})
   BEGIN SEQUENCE
      x := 7 / zero
      Emit(handle, "unexpected divide", "-")
   RECOVER USING x
      Emit(handle, "error type", ValType(x))
      Emit(handle, "error code", LTrim(Str(x:GenCode)) + "/" + LTrim(Str(x:SubCode)))
      Emit(handle, "operator", x:Operation)
      Emit(handle, "description", x:Description)
      Emit(handle, "can substitute", IIF(x:CanSubstitute, "T", "F"))
      Emit(handle, "subsystem", x:SubSystem)
      Emit(handle, "args", LTrim(Str(Len(x:Args))) + "/" + LTrim(Str(x:Args[1])))
   END
   ErrorBlock({|| 99})
   x := 7 / zero
   Emit(handle, "substitute", LTrim(Str(x)))
   ErrorBlock(old)
   Emit(handle, "restored", ValType(ErrorBlock()))
   x := ErrorNew()
   Emit(handle, "new error", ValType(x:Args) + "/" + ValType(x:Cargo) + "/" + LTrim(Str(x:Severity)))
   x:Cargo := "deferred"
   Emit(handle, "new payload", x:Cargo)
   FClose(handle)
   ErrorLevel(7)
   BREAK
   ErrorLevel(8)
   RETURN
PROCEDURE FromCall
   BREAK "from a routine"
   RETURN
PROCEDURE Emit(nOut, cLabel, cValue)
   FWrite(nOut, cLabel + "=" + cValue + Chr(13) + Chr(10))
   RETURN
