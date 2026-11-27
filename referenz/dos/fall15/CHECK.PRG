PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" )
   LOCAL cExpr := "nBase + 12", cTarget := "nBase", cField := "VALUE", cCall
   MEMVAR nBase, nExtra, cStem
   PRIVATE nBase := 30, nExtra := 8, cStem := "nEx"
   Show( nOut, "expression", &(cExpr) )
   Show( nOut, "short syntax", &cExpr. )
   Show( nOut, "outer expression", 3 * &(cExpr) )
   &cTarget. := 50
   Show( nOut, "assignment", nBase )
   cCall := "Double( nExtra )"
   Show( nOut, "call", &(cCall) )
   Show( nOut, "suffix", &cStem.tra )
   DbCreate( "DATA.DBF", { { "VALUE", "N", 4, 0 } } )
   USE DATA
   APPEND BLANK
   REPLACE VALUE WITH 7
   Show( nOut, "qualified expression", &( "DATA->" + cField ) )
   Show( nOut, "macro field", FIELD->&cField. )
   Show( nOut, "field name expression", &( cField ) )
   REPLACE &cField. WITH 19
   Show( nOut, "dynamic replace", FieldGet( 1 ) )
   &( "FIELD->" + cField ) := 25
   Show( nOut, "dynamic qualified assignment", FieldGet( 1 ) )
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

FUNCTION Double( nValue )
   RETURN nValue * 2

PROCEDURE Show( nOut, cLabel, nValue )
   FWrite( nOut, cLabel + "=" + LTrim( Str( nValue ) ) + Chr( 13 ) + Chr( 10 ) )
   RETURN
