#include "CLASS(Y).CH"

PROCEDURE Main()
   LOCAL oErstes := Fundstueck():New("Joystick")
   LOCAL oZweites := Fundstueck():New("Diskette")
   LOCAL oArchiv := Archivstueck():New("Handbuch")

   ? "Funde: " + LTrim(Str(oErstes:Anzahl()))
   ? "Archiv: " + LTrim(Str(oArchiv:Anzahl()))
   ? "Zweiter Fund: " + oZweites:cName
RETURN

CREATE CLASS Fundstueck
EXPORT:
   VAR cName READONLY
   CLASS VAR nAnzahl
   CLASS METHOD InitClass
   METHOD Init, Anzahl
END CLASS

METHOD InitClass()
   ::nAnzahl := 0
RETURN Self

METHOD Init(cName)
   ::cName := cName
   ::Class:nAnzahl += 1
RETURN Self

METHOD Anzahl()
RETURN ::Class:nAnzahl

CREATE CLASS Archivstueck FROM Fundstueck
EXPORT:
   CLASS METHOD InitClass
END CLASS

METHOD InitClass()
   ::nAnzahl := 0
RETURN Self
