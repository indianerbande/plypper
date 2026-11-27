PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), cData := "A.B-C,D!E??", cToken
   Line( nOut, "before=" + Yes( TokenEnd() ) + "/" + Num( TokenAt() ) + "/" + Yes( TokenInit() ) )
   Line( nOut, "init=" + Yes( TokenInit( @cData, "!?.,-" ) ) + "/[" + cData + "]/" + Num( TokenAt() ) )
   DO WHILE ! TokenEnd()
      cToken := TokenNext()
      State( nOut, cToken )
   ENDDO
   cToken := TokenNext()
   State( nOut, cToken )
   Line( nOut, "rewind=" + Yes( TokenInit() ) )
   cToken := TokenNext( cData )
   State( nOut, cToken )
   cData := ",a,,b,"
   TokenInit( @cData, ",", 1 )
   DO WHILE ! TokenEnd()
      cToken := TokenNext( cData )
      State( nOut, cToken )
   ENDDO
   cData := "0/1,2"
   Line( nOut, "by value=" + Yes( TokenInit( cData, ",/" ) ) + "/" + cData )
   cToken := TokenNext()
   State( nOut, cToken )
   Line( nOut, "upper=" + TokenUpper( "aBc,dEf,gHi", ",", 2 ) )
   Line( nOut, "lower=" + TokenLower( "ABc,DEf,GHi", ",", 2 ) )
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE State( nOut, cToken )
   Line( nOut, "[" + cToken + "]=" + Num( TokenAt() ) + "/" + Num( TokenAt( .T. ) ) + "/" + Yes( TokenEnd() ) )
   RETURN

FUNCTION Yes( lValue )
   RETURN IIF( lValue, "Y", "N" )

FUNCTION Num( nValue )
   RETURN LTrim( Str( nValue ) )

PROCEDURE Line( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
