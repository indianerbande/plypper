"""Public functions selected by the installed RCOOP.LIB link profile."""

from .rcoop_data import RCOOP_DATA_FUNCTIONS
from .rcoop_procs import RCOOP_PROCS_FUNCTIONS
from .rcoop_system import RCOOP_SYSTEM_FUNCTIONS
from .rcoop_ui import RCOOP_UI_FUNCTIONS


def module_entry(vm, *args):
    """Clipper's implicit top-level procedure for a definitions-only source file."""
    return None


MODULE_ENTRIES = (
    "_ADDS _BAR _BLIST _BUT _COLORS _DB _DBCLAUS _DBFLDA _DBFLD_I _DBFLD_V _DBINDEX _DBIND_L "
    "_DBINFO _DBREC _DBRECA _DBSTRUC _DBTABLE _DBTRANS _DBVIEW _DESK _EERROR _ERRSYS _FKEYS "
    "_HLP _HLPCRT _HLPFUNC _LEVEL _MENU _NET _OFUNC _PAL _PLIST _PRINT _PROMPT _REG _RGB _SCREEN "
    "_SCRIPT _STRING _SYSDB _SYSFUNC _SYSTAB _SYSVAR _USER _WIN _XNET"
).split()
RCOOP_FUNCTIONS = dict.fromkeys(MODULE_ENTRIES, module_entry)
for group in (RCOOP_DATA_FUNCTIONS, RCOOP_UI_FUNCTIONS, RCOOP_SYSTEM_FUNCTIONS, RCOOP_PROCS_FUNCTIONS):
    for name, function in group.items():
        RCOOP_FUNCTIONS[name] = RCOOP_FUNCTIONS[name[:10]] = function


# The linker resolves application-supplied callbacks and library overrides by public name.
RCOOP_LINK_NAMES = {symbol[:10] for symbol in RCOOP_FUNCTIONS} | {"FINDSYSTAB", "SELECTCOLO", "GETPRINTER"}

# These routines assign their parameters in the original module.
RCOOP_REFERENCES = {"UPRIGHT", "DELEXT", "EXTENSION", "ENCRYPT", "DECRYPT", "LOGICAL", "LEADINGZERO",
                    "LEADINGZER", "INDEXEXPRESSION", "INDEXEXPRE", "MENUCOLOR", "POPUP", "POPUP2",
                    "MENUMASK", "SHADOWBOX", "FLAGGE", "JANEIN", "EINGABE", "WAITFORKEY",
                    "SHOWERROR", "NACHFRAGE", "CHECKPRN", "KANTE", "SETUPVAR", "SDBUSE", "ADD2SYSDB", "EDITSYSDB"}
