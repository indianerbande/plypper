PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), nInput := FCreate( "TOKENS.TXT" )
   LOCAL n := 0, cToken, cFirst := "", cBefore := "", cAfter := "", cLast := ""
   FWrite( nInput, Replicate( "abcd,", 1999 ) + "BOUNDARY,tail,omega" )
   FClose( nInput )
   Line( nOut, "init=" + Num( FTokenInit( "TOKENS.TXT", "," ) ) )
   DO WHILE ! FTokenEnd()
      cToken := FTokenNext()
      IF ! Empty( cToken )
         n += 1
         IF n == 1
            cFirst := cToken
         ELSEIF n == 1999
            cBefore := cToken
         ELSEIF n == 2000
            cAfter := cToken
         ENDIF
         cLast := cToken
      ENDIF
   ENDDO
   Line( nOut, "tokens=" + Num( n ) + "/" + cFirst + "/" + cBefore + "/" + cAfter + "/" + cLast )
   Line( nOut, "missing=" + Num( FTokenInit( "MISSING.TXT", "," ) ) )
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

FUNCTION Num( nValue )
   RETURN LTrim( Str( nValue ) )

PROCEDURE Line( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
