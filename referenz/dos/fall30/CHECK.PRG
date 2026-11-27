PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), nCount, nSum := 0, nMean
   FIELD VALUE
   DbCreate( "DATA.DBF", { { "VALUE", "N", 5, 0 } } )
   USE DATA
   Add( 10 )
   Add( 20 )
   Add( 30 )
   Add( 40 )
   Add( 50 )
   GO 2
   COUNT TO nCount
   Line( nOut, "count=" + Num( nCount ) + "/" + Num( RecNo() ) )
   COUNT FOR VALUE >= 30 TO nCount
   SUM VALUE TO nSum FOR VALUE >= 20
   AVERAGE VALUE TO nMean
   Line( nOut, "aggregate=" + Num( nCount ) + "/" + Num( nSum ) + "/" + LTrim( Str( nMean, 8, 2 ) ) )
   GO 2
   nSum := 0
   DbEval( {|| nSum += VALUE }, NIL, NIL, 2 )
   Line( nOut, "next scope=" + Num( nSum ) + "/" + Num( RecNo() ) )
   GO 1
   nSum := 0
   DbEval( {|| nSum += VALUE }, {|| VALUE > 10 }, {|| VALUE <= 30 } )
   Line( nOut, "while scope=" + Num( nSum ) + "/" + Num( RecNo() ) )
   nSum := 0
   DbEval( {|| nSum += VALUE }, NIL, NIL, NIL, 2 )
   Line( nOut, "record scope=" + Num( nSum ) + "/" + Num( RecNo() ) )
   GO 4
   nSum := 0
   DbEval( {|| nSum += VALUE }, NIL, NIL, NIL, NIL, .T. )
   Line( nOut, "rest scope=" + Num( nSum ) + "/" + Num( RecNo() ) )
   GO 2
   DELETE
   SET DELETED ON
   SET FILTER TO VALUE <= 40
   COUNT TO nCount
   SUM VALUE TO nSum
   Line( nOut, "filtered=" + Num( nCount ) + "/" + Num( nSum ) )
   SET FILTER TO
   AVERAGE VALUE TO nMean FOR VALUE < 1
   Line( nOut, "empty average=" + Num( nMean ) )
   REPLACE ALL VALUE WITH VALUE + 1 FOR VALUE < 25
   SUM VALUE TO nSum
   Line( nOut, "replace all=" + Num( nSum ) )
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Add( nValue )
   APPEND BLANK
   REPLACE VALUE WITH nValue
   RETURN

FUNCTION Num( n )
   RETURN LTrim( Str( n ) )

PROCEDURE Line( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
