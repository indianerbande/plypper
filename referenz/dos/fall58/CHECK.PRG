#include "set.ch"
PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), cInitial, cSaved
SET EXCLUSIVE ON
SET CENTURY OFF
cInitial := CSetAll()
Emit(h,"initial profile",cInitial)
Emit(h,"initial size",Len(cInitial))
Emit(h,"exact old",CSetExac(.T.))
Emit(h,"exact command value",Set(_SET_EXACT))
Emit(h,"logical string ignored",CSetExac("OFF"))
Emit(h,"exact after string",CSetExac())
Emit(h,"exclusive old",CSetExcl(.F.))
Emit(h,"softseek old",CSetSoft(.T.))
Emit(h,"unique old",CSetUniq(.T.))
Emit(h,"deleted old",CSetDele(.T.))
Emit(h,"confirm old",CSetConf(.T.))
Emit(h,"escape old",CSetEsca(.F.))
Emit(h,"century old",CSetCent(.T.))
Emit(h,"date format after century",Set(_SET_DATEFORMAT))
cSaved := CSetAll()
Emit(h,"modified profile",cSaved)
Emit(h,"restore returns previous",CSetAll(cInitial))
Emit(h,"initial roundtrip",CSetAll())
SET DECIMALS TO 6
SET DEFAULT TO MYDATA
Emit(h,"restore from snapshot",CSetAll(cSaved))
Emit(h,"restored exact",Set(_SET_EXACT))
Emit(h,"restored exclusive",Set(_SET_EXCLUSIVE))
Emit(h,"restored softseek",Set(_SET_SOFTSEEK))
Emit(h,"restored unique",Set(_SET_UNIQUE))
Emit(h,"restored deleted",Set(_SET_DELETED))
Emit(h,"restored confirm",Set(_SET_CONFIRM))
Emit(h,"restored escape",Set(_SET_ESCAPE))
Emit(h,"restored century",CSetCent())
Emit(h,"decimals remain live",Set(_SET_DECIMALS))
Emit(h,"default remains live",Set(_SET_DEFAULT))
Emit(h,"invalid profile return",CSetAll("bad"))
Emit(h,"zero profile return",CSetAll(Replicate(Chr(0),21)))
Emit(h,"profile after invalid values",CSetAll(NIL))
Emit(h,"century unknown string",CSetCent("bad"))
Emit(h,"century after unknown",CSetCent())
FClose(h)
ErrorLevel(7)
RETURN

PROCEDURE Emit(h,cLabel,x)
LOCAL cType := ValType(x), c
DO CASE
CASE cType=="C"
 c:=x
CASE cType=="N"
 c:=LTrim(Str(x,12,0))
CASE cType=="L"
 c:=IIf(x,"T","F")
OTHERWISE
 c:=""
ENDCASE
FWrite(h,cLabel+"="+cType+":"+c+Chr(13)+Chr(10))
RETURN
