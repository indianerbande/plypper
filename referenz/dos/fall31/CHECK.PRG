PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" )
   Show( nOut, "literal", Str( 12.50 ) )
   Show( nOut, "width", Str( 12.50, 7 ) )
   Show( nOut, "round width", Str( 12.50, 7, 0 ) )
   Show( nOut, "too small", Str( 12.50, 2, 2 ) )
   Show( nOut, "division", Str( 1 / 3 ) )
   Show( nOut, "division exact", Str( 6 / 3 ) )
   Show( nOut, "calc add", Str( 1.20 + 1.3 ) )
   Show( nOut, "calc times", Str( 1.20 * 1.3 ) )
   Show( nOut, "zero pad", StrZero( -12.345, 8, 2 ) )
   Show( nOut, "zero default", StrZero( 12.50, 8 ) )
   Show( nOut, "val text", Str( Val( "  -12.50XYZ" ) ) )
   Show( nOut, "val zero", Str( Val( "no number" ) ) )
   Show( nOut, "val dot", Str( Val( ".75" ) ) )
   Show( nOut, "round", Str( Round( 12.345, 2 ), 8, 2 ) )
   Show( nOut, "round negative", Str( Round( -12.345, 2 ), 8, 2 ) )
   Show( nOut, "round places", Str( Round( 125, -1 ) ) )
   Show( nOut, "abs", Str( Abs( -0.75 ) ) )
   SET DECIMALS TO 4
   Show( nOut, "decimals", Str( 1 / 3 ) )
   Show( nOut, "integer", Str( 13 ) )
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Show( nOut, cTitle, cValue )
   FWrite( nOut, cTitle + "=[" + cValue + "]" + Chr( 13 ) + Chr( 10 ) )
   RETURN
