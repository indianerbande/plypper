#include "FILEIO.CH"

PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), nFile, nRead, cBuffer := "______", cText
   nFile := FOpen( "MISSING.BIN", FO_READ )
   Line( nOut, "missing=" + Num( nFile ) + "/" + Num( FError() ) )
   nFile := FCreate( "DATA.BIN", FC_NORMAL )
   Line( nOut, "create=" + Num( FError() ) )
   Line( nOut, "write=" + Num( FWrite( nFile, "AB" + Chr( 0 ) + "CDZ", 5 ) ) )
   Line( nOut, "rewind=" + Num( FSeek( nFile, 0, FS_SET ) ) )
   cText := FReadStr( nFile, 4 )
   Line( nOut, "readstr=" + cText + "/" + Num( FSeek( nFile, 0, FS_RELATIVE ) ) )
   FSeek( nFile, 1, FS_SET )
   nRead := FRead( nFile, @cBuffer, 4 )
   Line( nOut, "read=" + Num( nRead ) + "/" + Left( cBuffer, 1 ) + "/" + Num( Asc( SubStr( cBuffer, 2, 1 ) ) ) + "/" + Right( cBuffer, 4 ) )
   nRead := FRead( nFile, @cBuffer, 4 )
   Line( nOut, "eof=" + Num( nRead ) + "/" + Num( FError() ) )
   FSeek( nFile, -2, FS_END )
   Line( nOut, "truncate=" + Num( FWrite( nFile, "", 0 ) ) + "/" + Num( FSeek( nFile, 0, FS_END ) ) )
   FClose( nFile )
   Line( nOut, "closed=" + Num( FRead( nFile, @cBuffer, 2 ) ) + "/" + Num( FError() ) )
   nFile := FOpen( "data.bin", FO_READWRITE )
   FSeek( nFile, 0, FS_END )
   FWrite( nFile, "Z" )
   FClose( nFile )
   Line( nOut, "rename=" + Num( FRename( "DATA.BIN", "RENAMED.BIN" ) ) )
   Line( nOut, "present=" + Yes( File( "RENAMED.BIN" ) ) + "/" + Yes( File( "DATA.BIN" ) ) )
   Line( nOut, "erase=" + Num( FErase( "RENAMED.BIN" ) ) + "/" + Yes( File( "RENAMED.BIN" ) ) )
   Line( nOut, "bin16=" + Num( Bin2I( I2Bin( -2 ) ) ) + "/" + Num( Bin2W( I2Bin( -2 ) ) ) )
   Line( nOut, "bin32=" + Num( Bin2L( L2Bin( -65537 ) ) ) )
   nFile := FCreate( "TOOL.TXT" )
   FWrite( nFile, "AB" + Chr( 26 ) + "CD" )
   FClose( nFile )
   Line( nOut, "filestr offset=" + FileStr( "TOOL.TXT", 1, 1 ) + "/" + Num( FileSize( "TOOL.TXT" ) ) )
   Line( nOut, "ctrlz=" + FileStr( "TOOL.TXT", , , .T. ) + "/" + Num( Len( FileStr( "TOOL.TXT" ) ) ) )
   Line( nOut, "size missing=" + Num( FileSize( "NO.TXT" ) ) )
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

FUNCTION Num( nValue )
   RETURN LTrim( Str( nValue ) )

FUNCTION Yes( lValue )
   RETURN IIF( lValue, "Y", "N" )

PROCEDURE Line( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
