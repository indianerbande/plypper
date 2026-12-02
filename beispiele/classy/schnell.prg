#include "CLASS(Y).CH"

CREATE CLASS Schnellzaehler FROM Zaehler
EXPORT:
   METHOD Schritt
END CLASS

METHOD Schritt(nAnzahl)
RETURN ::Super:Schritt(2 * nAnzahl)
