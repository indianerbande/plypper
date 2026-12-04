"""Public OOP.LIB functions, including the original ten-character link names."""

from .oop_data import OOP_DATA_FUNCTIONS
from .oop_files import OOP_FILE_FUNCTIONS
from .oop_input import key_input, oop_eingabe, x2c
from .oop_menus import OOP_MENU_FUNCTIONS
from .oop_system import OOP_SYSTEM_FUNCTIONS, OOP_SYSTEM_REFERENCE_FUNCTIONS
from .oop_tools import cvt_to_char, cvt_to_num, del_extension, del_last_dir, del_path


OOP_FUNCTIONS = {
    **OOP_DATA_FUNCTIONS, **OOP_FILE_FUNCTIONS, **OOP_MENU_FUNCTIONS, **OOP_SYSTEM_FUNCTIONS,
    "KEYINPUT": key_input, "EINGABE": oop_eingabe, "X2C": x2c,
    "DELPATH": del_path, "DELEXTENSION": del_extension, "DELEXTENSI": del_extension,
    "DELLASTDIR": del_last_dir, "CVT2CHAR": cvt_to_char, "CVT2NUM": cvt_to_num,
}
OOP_REFERENCE_FUNCTIONS = OOP_SYSTEM_REFERENCE_FUNCTIONS | {
    "ADDFIELDS", "DELLASTDIR", "FILESASBAR", "PREPNAME", "SKIPFUNCTION", "SKIPFUNCTI",
}
