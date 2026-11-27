PROCEDURE Main
   LOCAL nFile := FCreate("RESULT.TXT"), nTotal := 5, bApply, bNext, bOnly
   bApply := {|nValue, ; // the parameter list continues
      nBonus| ;
      nTotal += nValue ;
         * 2, ;
      nTotal += nBonus, ; && an inline comment preserves the continuation
      nTotal }
   Emit(nFile, "first evaluation", Eval(bApply, 4, 1))
   Emit(nFile, "second evaluation", Eval(bApply, 2, 3))
   Emit(nFile, "captured total", nTotal)

   bNext := {|nValue| ;
      Eval({|nValue| ;
         nValue + 1 }, 10), ;
      Eval({|nInner| ;
         nInner * 3 }, nValue) }
   Emit(nFile, "nested blocks", Eval(bNext, 4))
   bOnly := {|| ;
      ; // this line also has a continuation marker
      /* comment before the expression */ nTotal + 2 }
   Emit(nFile, "semicolon and comment", Eval(bOnly))
   * A leading asterisk is a comment here.
   Emit(nFile, "escaped block first", Eval(MakeCounter(7), 2))
   bNext := MakeCounter(20)
   Emit(nFile, "escaped block second", Eval(bNext, 3))
   Emit(nFile, "escaped block third", Eval(bNext, 4))
   FClose(nFile)
   ErrorLevel(7)
   RETURN

FUNCTION MakeCounter(nStart)
   LOCAL nCurrent := nStart
   RETURN {|nStep| ;
      nCurrent += nStep, ;
      nCurrent }

PROCEDURE Emit(nFile, cLabel, nValue)
   FWrite(nFile, cLabel + "=" + LTrim(Str(nValue)) + Chr(13) + Chr(10))
   RETURN
