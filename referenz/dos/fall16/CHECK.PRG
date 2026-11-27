PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), aData[4], aMatrix[2, 3], aClone
   LOCAL nSum := 0, aCopy := { 8, 9, 10, 11 }, aWords := { "ABC", "AB", "XY" }
   AFIll( aData, 7 )
   AFIll( aData, 3, 2, 2 )
   Show( nOut, "fill", aData )
   aMatrix[2, 3] := 9
   aClone := AClone( aMatrix )
   aClone[2, 3] := 99
   Show( nOut, "matrix", { Len( aMatrix ), Len( aMatrix[2] ), aMatrix[2, 3], aClone[2, 3] } )
   Show( nOut, "add", { AAdd( aData, 5 ), Len( aData ) } )
   AIns( aData, 2 )
   Show( nOut, "insert", aData )
   ADel( aData, 3 )
   Show( nOut, "delete", aData )
   ASize( aData, 3 )
   Show( nOut, "resize", aData )
   ACOPY( aCopy, aData, 2, 2, 2 )
   Show( nOut, "copy", aData )
   ACOPY( aCopy, aCopy, 1, 3, 2 )
   Show( nOut, "overlap copy", aCopy )
   Show( nOut, "scan", { AScan( aData, 9 ), AScan( aData, {|n| n > 9 } ), AScan( aData, 99 ) } )
   SET EXACT OFF
   Show( nOut, "scan prefix", { AScan( aWords, "AB" ) } )
   SET EXACT ON
   Show( nOut, "scan exact", { AScan( aWords, "AB" ) } )
   AEval( aData, {|n, i| Accumulate( @nSum, n * i ) }, 2, 2 )
   Show( nOut, "eval", { nSum } )
   ASort( aData )
   Show( nOut, "sort", aData )
   ASort( aData, 1, Len( aData ), {|x, y| x > y } )
   Show( nOut, "sort reverse", aData )
   aData := Array( 2, 2 )
   aData[1][2] := 40
   Show( nOut, "new array", { aData[1][2], aData[2][2] } )
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

FUNCTION Accumulate( nTarget, nAmount )
   nTarget := nTarget + nAmount
   RETURN nTarget

PROCEDURE Show( nOut, cLabel, aValues )
   LOCAL n, cText := cLabel + "="
   FOR n := 1 TO Len( aValues )
      IF n > 1
         cText := cText + "/"
      ENDIF
      cText := cText + IIF( aValues[n] == NIL, "NIL", LTrim( Str( aValues[n] ) ) )
   NEXT
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
