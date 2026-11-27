PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), nStock, nFlags
   FIELD AMOUNT IN STOCK
   FIELD FLAG IN FLAGS

   DbCreate( "STOCK.DBF", { { "CODE", "C", 8, 0 }, { "AMOUNT", "N", 7, 2 } }, "DBFNTX" )
   DbCreate( "FLAGS.DBF", { { "CODE", "C", 8, 0 }, { "FLAG", "L", 1, 0 } }, "DBFNTX" )
   USE STOCK
   nStock := Select()
   APPEND BLANK
   REPLACE CODE WITH "ALFA", AMOUNT WITH 3.125
   APPEND BLANK
   FIELD->CODE := "BETA"
   AMOUNT := -1.125
   GO TOP

   USE FLAGS NEW
   nFlags := Select()
   APPEND BLANK
   REPLACE CODE WITH "FIRST"
   FLAG := .T.
   APPEND BLANK
   REPLACE CODE WITH "SECOND"
   FLAGS->FLAG := .F.
   GO TOP

   WriteLine( nOut, "areas=" + LTrim( Str( nStock ) ) + "/" + LTrim( Str( nFlags ) ) )
   WriteLine( nOut, "selected=" + Alias() + "/" + Alias( nStock ) )
   WriteLine( nOut, "fields=" + RTrim( STOCK->CODE ) + "/" + RTrim( FIELD->CODE ) )
   WriteLine( nOut, "amount=" + LTrim( Str( AMOUNT, 7, 2 ) ) )
   IF FLAG
      WriteLine( nOut, "flag=Y" )
   ENDIF
   SELECT STOCK
   SKIP
   WriteLine( nOut, "selected=" + Alias() + "/" + LTrim( Str( Select( "FLAGS" ) ) ) )
   WriteLine( nOut, "fields=" + RTrim( FIELD->CODE ) + "/" + RTrim( FLAGS->CODE ) )
   WriteLine( nOut, "amount=" + LTrim( Str( AMOUNT, 7, 2 ) ) )
   CLOSE DATABASES
   USE FLAGS ALIAS REVIEW READONLY
   GO BOTTOM
   IF ! REVIEW->FLAG
      WriteLine( nOut, "reopen=" + Alias() + "/" + RTrim( REVIEW->CODE ) + "/N" )
   ENDIF
   CLOSE DATABASES
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE WriteLine( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
