#include "CORE.CH"

PROCEDURE Main
   LOCAL n, nSum := 0, aData := { 2, 4, 6 }, cCase := "", nOut
   LOCAL nLimit := 3, nStep := 1
   nOut := FCreate( "RESULT.TXT" )
#ifndef MIXED
   WriteLine( nOut, "DEFINE=" + LTrim( Str( Mixed ) ) )
#else
   WriteLine( nOut, "DEFINE=uppercase" )
#endif
#undef Mixed
#ifdef Mixed
   WriteLine( nOut, "DEFINE=still defined" )
#endif
#ifdef FACTOR
   FOR n := 1 TO nLimit STEP nStep
      IF n = 1
         aData[n] := TWICE( aData[n] + 1 )
      ELSEIF n == 2
         LOOP
      ELSE
         aData[n] := TIMESFACTOR( aData[n] )
      ENDIF
      nSum := nSum + aData[n]
   NEXT
#else
   nSum := -1
#endif
   DO CASE
      CASE nSum < 20
         cCase := "low"
      CASE nSum >= 24 .AND. .NOT. ( nSum > 30 )
         cCase := "match"
      OTHERWISE
         cCase := "other"
   ENDCASE
   FOR n := 5 TO 1 STEP -2
      nSum := nSum + n
      IF n = 3
         EXIT
      ENDIF
   NEXT
   WriteLine( nOut, cCase + "=" + LTrim( Str( nSum ) ) )
   nLimit := 3
   nStep := 1
   FOR n := 1 TO nLimit STEP nStep
      nLimit := 4
      nStep := 2
   NEXT
   WriteLine( nOut, "FOR=" + LTrim( Str( n ) ) )
   SET EXACT OFF
   cCase := "set"
   IF "ABC" = "AB" .AND. "ABC" != "XY"
      cCase := cCase + "-prefix"
   ENDIF
   SET EXACT ON
   IF "AB " = "AB" .AND. .NOT. ( "AB " == "AB" )
      cCase := cCase + "-exact"
   ENDIF
   IF .T. .OR. Never()
      cCase := cCase + "-short"
   ENDIF
   WriteLine( nOut, cCase + "/" + LTrim( Str( ErrorLevel() ) ) )
   WriteLine( nOut, "NUM=" + LTrim( Str( ( 3.5 + 3 / 2 ) * 2 ^ 2 + 5 % 3, 8, 2 ) ) )
   n := 4
   Increment( @n )
   WriteLine( nOut, "REF=" + LTrim( Str( n ) ) )
   WriteLine( nOut, "STATIC=" + LTrim( Str( NextNumber() ) ) + "/" + LTrim( Str( NextNumber() ) ) )
   WriteLine( nOut, "TEXT=" + Upper( AllTrim( " aBc " ) ) + "/" + Lower( "ABC" ) + "/" + Replicate( "xy", 2 ) )
   WriteLine( nOut, "SUB=" + Left( "ABCD", 2 ) + "/" + Right( "ABCD", 2 ) )
   IF Empty( "  " ) .AND. Empty( {} ) .AND. Empty( NIL )
      WriteLine( nOut, "EMPTY=Y" )
   ENDIF
   n := IIF( .T., 5, Never() )
   WriteLine( nOut, "IIF=" + LTrim( Str( n ) ) + "/" + LTrim( Str( ErrorLevel() ) ) )
   CLS
   ? "console"
   ?? ":" + Chr( 142 )
   ? .T., 7, NIL
   ?
   WriteLine( nOut, "SCREEN1=[" + CharOdd( SaveScreen( 1, 0, 1, 10 ) ) + "]" )
   WriteLine( nOut, "SCREEN2=[" + CharOdd( SaveScreen( 2, 0, 2, 22 ) ) + "]" )
   WriteLine( nOut, "CURSOR=" + LTrim( Str( Row() ) ) + "/" + LTrim( Str( Col() ) ) )

   DbCreate( "NEW.DBF", { { "CODE", "C", 8, 0 }, { "PAYLOAD", "N", 4, 0 } }, "DBFNTX" )
   USE NEW EXCLUSIVE
   RECORD "ZEBRA" NUMBER 11
   RECORD "ALFA" NUMBER 22
   RECORD "MIKE" NUMBER 33
   INDEX ON CODE TO NEW
   GO TOP
   DO WriteLine WITH nOut, RTrim( FieldGet( 1 ) )
   SKIP
   DO WriteLine WITH nOut, RTrim( FieldGet( 1 ) )
   GO BOTTOM
   DO WriteLine WITH nOut, RTrim( FieldGet( 1 ) )
   GO 2
   DO WriteLine WITH nOut, RTrim( FieldGet( 1 ) )
   SET INDEX TO
   GO TOP
   DO WriteLine WITH nOut, RTrim( FieldGet( 1 ) )
   CLOSE DATABASES
   USE NEW INDEX NEW READONLY
   GO TOP
   WriteLine( nOut, "reopen=" + RTrim( FieldGet( 1 ) ) )
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

FUNCTION Never
   ErrorLevel( 8 )
   RETURN .F.

STATIC FUNCTION NextNumber
   STATIC n := 10
   n := n + 1
   RETURN n

PROCEDURE Increment( n )
   n := n + 1
   RETURN

PROCEDURE WriteLine( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
