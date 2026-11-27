PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), cOld
   cOld := SetColor( "W+/B,R/G" )
   Line( nOut, "old=" + cOld )
   Line( nOut, "set=" + SetColor() )
   CLS
   @ 1, 2 SAY "A"
   Line( nOut, "clear=" + Num( Attribute( 0, 0 ) ) )
   Line( nOut, "standard=" + Num( Attribute( 1, 2 ) ) )
   SET COLOR TO GR+/R
   @ 1, 3 SAY "B"
   Line( nOut, "command=" + SetColor() )
   Line( nOut, "yellow-red=" + Num( Attribute( 1, 3 ) ) )
   @ 1, 4 SAY "C" COLOR "N/W"
   @ 1, 5 SAY "D"
   Line( nOut, "say color=" + Num( Attribute( 1, 4 ) ) + "/" + Num( Attribute( 1, 5 ) ) )
   Line( nOut, "unchanged=" + SetColor() )
   SetColor( "R/B*,,G/N" )
   @ 1, 6 SAY "E"
   Line( nOut, "blink code=" + Num( Attribute( 1, 6 ) ) + "/" + SetColor() )
   SetColor( cOld )
   CLS
   Line( nOut, "reset=" + Num( Attribute( 1, 6 ) ) + "/" + SetColor() )
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

FUNCTION Attribute( nRow, nCol )
   RETURN Asc( SubStr( SaveScreen( nRow, nCol, nRow, nCol ), 2, 1 ) )

FUNCTION Num( n )
   RETURN LTrim( Str( n ) )

PROCEDURE Line( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
