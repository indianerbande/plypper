PROCEDURE MakeTable
   LOCAL n

   DbCreate( "ITEMS.DBF", { { "CODE", "C", 40, 0 }, { "PAYLOAD", "N", 5, 0 } }, "DBFNTX" )
   DbUseArea( .F., "DBFNTX", "ITEMS.DBF", "ITEMS", .F., .F. )

   AddItem( "ZEBRA", 100 )
   AddItem( "ALFA", 101 )
   AddItem( "MIKE", 102 )
   AddItem( "ALFA", 103 )
   AddItem( "ALFAZ", 104 )
   AddItem( "DELTA", 105 )
   AddItem( "MIKE", 106 )
   AddItem( Chr( 142 ) + "RGER", 107 )
   n := 36
   DO WHILE 0 < n
      AddItem( "ITEM" + StrZero( n, 2 ), n )
      n := n - 1
   ENDDO

   INDEX ON CODE TO ITEMS
   DbCloseArea()
   RETURN

PROCEDURE AddItem( cCode, nPayload )
   DbAppend()
   FieldPut( 1, cCode )
   FieldPut( 2, nPayload )
   RETURN
