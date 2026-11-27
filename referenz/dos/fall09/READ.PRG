PROCEDURE ReadPair
   LOCAL nOut := FCreate( "RESULT.TXT" )
   USE ITEMS INDEX ITEMS READONLY
   GO TOP
   DO WHILE ! Eof()
      WriteRecord( nOut )
      SKIP
   ENDDO
   SEEK "BETA"
   IF Found()
      WriteRecord( nOut )
   ENDIF
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE WriteRecord( nOut )
   FWrite( nOut, RTrim( FieldGet( 1 ) ) + "=" + LTrim( Str( FieldGet( 2 ) ) ) + Chr( 13 ) + Chr( 10 ) )
   RETURN
