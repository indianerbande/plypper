PROCEDURE Main
   LOCAL n := FCreate( "RESULT.TXT" )
   USE DATA INDEX UNIQ READONLY
   GO TOP
   DO WHILE ! Eof()
      Emit( n, "key" )
      SKIP
   ENDDO
   SEEK "A"
   Emit( n, "seek A" )
   GO 5
   Emit( n, "go to omitted" )
   SKIP
   Emit( n, "skip from omitted" )
   USE
   FClose( n )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Emit( n, cLabel )
   FWrite( n, cLabel + "=" + LTrim( Str( RecNo() ) ) + "/" + RTrim( FieldGet( 1 ) ) + "/" + LTrim( Str( LastRec() ) ) + "/" + Iif( Eof(), "E", "-" ) + Iif( Found(), "F", "-" ) + Chr( 13 ) + Chr( 10 ) )
   RETURN
