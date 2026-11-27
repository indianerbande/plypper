FUNCTION AddToBase( nAmount )
   MEMVAR nBase
   RETURN nBase + nAmount

PROCEDURE WriteResult( nFile, cName, cValue )
   FWrite( nFile, cName + "=" + cValue + Chr( 13 ) + Chr( 10 ) )
   RETURN
