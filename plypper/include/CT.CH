#ifndef _CT_DEFINED
#define _CT_DEFINED

#command SET FUNCTION <key> TO <text> => _Plypper_Set_Function(<key>, <text>) ; CSetFunc(<key>, <text>)
#command SET FUNCTION <key> [TO] => _Plypper_Set_Function(<key>, "")

#command USE <*arguments*> => _Plypper_CT_Use <arguments>
#translate SETCURSOR() => SETCURSOR(1, .F.) ; SETCURSOR(2, .T.)

EXTERNAL _S87KEYS
#command SET KEY <key> TO <procedure> => SetKey(<key>, {|caller, line, variable| <procedure>(caller, line, variable)}) ; CSetKey(<key>, <(procedure)>)
#command SET KEY <key> [TO] => SetKey(<key>, NIL) ; CSetKey(<key>, "")
#command SET TYPEAHEAD TO <size> => Set(14, <size>) ; _ClearKeyR()
#translate SAVESETKEY() => _SaveKey()
#translate RESTSETKEY(<snapshot>) => _RestKey(<snapshot>)

#endif
