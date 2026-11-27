#include "refer.ch"

PROCEDURE Main
   LOCAL nReport, nOffset := 4
   LOCAL bAdd := {|nValue| nValue + nOffset }
   PRIVATE nBase := 40

   nReport := FCreate( "RESULT.TXT" )
   IF nReport < 0
      ErrorLevel( 90 )
      RETURN
   ENDIF

   RECORD nReport, "version", Version()
   RECORD nReport, "private", LTrim( Str( AddToBase( 2 ) ) )
   nOffset := 7
   RECORD nReport, "codeblock", LTrim( Str( Eval( bAdd, 5 ) ) )
   RECORD nReport, "ct.charonly", CharOnly( "AB", "CABAC" )
   FClose( nReport )

   ErrorLevel( 7 )
   RETURN
