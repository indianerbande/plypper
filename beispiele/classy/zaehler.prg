#include "CLASS(Y).CH"

CREATE CLASS Zaehler
EXPORT:
   VAR nStand READONLY
   METHOD Init, Schritt, Kopiere
END CLASS

METHOD Init(nStart)
   ::nStand := nStart
RETURN Self

METHOD Schritt(nAnzahl)
   ::nStand += nAnzahl
RETURN ::nStand

METHOD Kopiere(nZiel)
   nZiel := ::nStand
RETURN NIL
