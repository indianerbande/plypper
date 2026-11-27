PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" )
   SET DATE AMERICAN
   SET CENTURY ON
   DbCreate( "DATA.DBF", { { "LABEL", "C", 8, 0 }, { "AMOUNT", "N", 8, 2 }, { "DUE", "D", 8, 0 } } )
   USE DATA
   Add( "POS", 42.1, CToD( "12/31/2000" ) )
   Add( "SMALL", -2.5, CToD( "12/31/1999" ) )
   Add( "ZERO", 0, CToD( "" ) )
   Add( "ONE", 1.13, CToD( "02/29/2000" ) )
   Add( "BIGNEG", -100, CToD( "12/24/2024" ) )
   Add( "MID", 39, CToD( "01/02/2000" ) )
   Add( "NEAR", -1.01, CToD( "01/01/2000" ) )
   Add( "MIN", -999.99, CToD( "01/01/1900" ) )
   Add( "LAST", 2.5, CToD( "02/29/2000" ) )
   Add( "BLANK", 50, CToD( "" ) )
   INDEX ON AMOUNT TO BYNUM
   INDEX ON DUE TO BYDATE
   SET INDEX TO BYNUM, BYDATE
   GO TOP
   DO WHILE ! Eof()
      Result( nOut, "num" )
      SKIP
   ENDDO
   SEEK -2.5
   Result( nOut, "negative" )
   SEEK -2.5001
   Result( nOut, "negative round" )
   SEEK 0
   Result( nOut, "zero" )
   SET SOFTSEEK ON
   SEEK -1.25
   Result( nOut, "soft num" )
   SET ORDER TO 2
   GO TOP
   DO WHILE ! Eof()
      Result( nOut, "date" )
      SKIP
   ENDDO
   SEEK CToD( "02/29/2000" )
   Result( nOut, "date match" )
   SEEK CToD( "02/28/2000" )
   Result( nOut, "soft date" )
   SEEK CToD( "" )
   Result( nOut, "empty date" )
   REPLACE DUE WITH CToD( "01/02/2001" ), AMOUNT WITH 3.4
   COMMIT
   SET ORDER TO 1
   SEEK 3.4
   Result( nOut, "updated num" )
   SET ORDER TO 2
   SEEK CToD( "01/02/2001" )
   Result( nOut, "updated date" )
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Add( cLabel, nAmount, dDue )
   APPEND BLANK
   REPLACE LABEL WITH cLabel, AMOUNT WITH nAmount
   REPLACE DUE WITH dDue
   RETURN

PROCEDURE Result( nOut, cLabel )
   LOCAL cText := cLabel + "=" + RTrim( FieldGet( 1 ) ) + "/" + LTrim( Str( FieldGet( 2 ), 8, 2 ) )
   cText := cText + "/[" + DToS( FieldGet( 3 ) ) + "]/" + IIF( Found(), "F", "-" )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
