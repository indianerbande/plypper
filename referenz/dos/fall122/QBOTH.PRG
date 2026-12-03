#include "CLASS(Y).CH"
#include "CSYMULTI.CH"
CREATE CLASS Both FROM LSide, RSide
EXPORT:
   VAR nVal IN RSide
   VAR named IS nVal IN RSide
END CLASS
