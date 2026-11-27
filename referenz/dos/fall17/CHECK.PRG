PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), n := 3
   MEMVAR nTotal, lFlag, uLoose
   PUBLIC nTotal := 10, lFlag
   PRIVATE uLoose
   WriteLine( nOut, "defaults=" + ValType( lFlag ) + "/" + ValType( uLoose ) )
   WriteLine( nOut, "public=" + Num( Shared() ) )
   WriteLine( nOut, "private shadow=" + Num( Shadow() ) + "/" + Num( Shared() ) )
   ReDeclare()
   WriteLine( nOut, "redeclare=" + Num( Shared() ) )
   DO Touch WITH n, nOut
   WriteLine( nOut, "do-name=" + Num( n ) )
   DO Touch WITH (n), nOut
   WriteLine( nOut, "do-expr=" + Num( n ) )
   Touch( n, nOut )
   WriteLine( nOut, "call-name=" + Num( n ) )
   Touch( @n, nOut )
   WriteLine( nOut, "call-ref=" + Num( n ) )
   Missing( nOut )
   RELEASE nTotal
   PUBLIC nTotal := 40
   WriteLine( nOut, "new public=" + Num( Shared() ) )
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Touch
   PARAMETERS nValue, nOutput
   nValue := nValue + 3
   WriteLine( nOutput, "dynamic parameter=" + Num( Peek() ) )
   RETURN

PROCEDURE Missing
   PARAMETERS nOutput, xMissing
   WriteLine( nOutput, "missing=" + ValType( xMissing ) )
   RETURN

FUNCTION Peek
   MEMVAR nValue
   RETURN nValue

FUNCTION Shared
   MEMVAR nTotal
   RETURN nTotal

FUNCTION Shadow
   MEMVAR nTotal
   PRIVATE nTotal := 99
   RETURN Shared()

PROCEDURE ReDeclare
   MEMVAR nTotal
   PUBLIC nTotal := 22
   RETURN

FUNCTION Num( nValue )
   RETURN LTrim( Str( nValue ) )

PROCEDURE WriteLine( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
