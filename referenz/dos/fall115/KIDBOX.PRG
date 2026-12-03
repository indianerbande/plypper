#include "CLASS(Y).CH"
CREATE CLASS KidBox FROM ParBox
EXPORT:
   VAR target
   VAR value IS nVal
   VAR width IS nVal TO target
   MESSAGE Display IS Show TO target
   MESSAGE BumpIt METHOD DoBump
   MESSAGE Empty IS NULL
   MESSAGE Pending IS DEFERRED
   MESSAGE Show METHOD KidShow
   CLASS MESSAGE Info IS InfoText
END CLASS
METHOD DoBump(n)
   n := n+1
RETURN NIL
METHOD KidShow
RETURN "child"
