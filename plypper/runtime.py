"""Stack bytecode execution and the first Clipper runtime functions."""

from dataclasses import dataclass
from decimal import Decimal, DecimalException
from fnmatch import fnmatchcase
import operator
import os
from pathlib import Path, PureWindowsPath
import re
import subprocess
from time import monotonic, sleep

from .arrays import ARRAY_FUNCTIONS
from .basecls import BASECLS_FUNCTIONS
from .basecls_mouse import BaseMouse, enable_driver, mouse_record_pointer
from .blob import BLOB_FUNCTIONS
from .browse import CallbackBrowse, TBColumn, TBrowse
from .choice import achoice
from .clipper_output import alert, device_output, device_picture, device_position, display_at, display_output, standard_output
from .clipper_tools import SEARCH_FUNCTIONS, TOOLS_FUNCTIONS, TOOLS_REFERENCE_ARGUMENTS, Search, TokenEnvironment, char_arg, ct53_hex_bytes
from .classy import (SCALAR_CLASSES, ClassDefinition, ClassInstance, ClassScopeError, ClassSymbol, SuperReceiver,
                     UnknownMessage, check_visibility, class_receiver, has_visibility, variable_slot, variable_storage)
from .compiler import FORMAT, FORMAT_VERSION, compile_macro, macro_tokens
from .database import DATABASE_FUNCTIONS, RDD_DRIVERS, WORK_AREA_FUNCTIONS, Database, TransferFileError, WorkAreas
from .dbf import FieldTypeError, is_dbf
from .dbxstore import DBX_FUNCTIONS, DbxStores
from .extend import EXTEND_FUNCTIONS, EXTEND_OVERRIDES
from .dbedit import dbedit
from .dates import ClipperDate, DateSettings, date_name, date_part, weekday
from .file_io import (
    DirectoryTools, FileCopies, FileHandles, FileSearch, binary_to_integer, delete_files, file_check,
    erase_file, file_exists, file_valid, integer_to_binary, move_file, rename_file, set_file_attributes, set_file_datetime, true_name,
)
from .forms import Form, Get, GetBinding
from .get_controls import GetControl, RadioButton
from .flipper import BIOS_MODE, FLIPPER_FUNCTIONS, FLIPPER_REFERENCE_FUNCTIONS, Flipper, GraphicsScreen
from .memo import MemoText, character_value
from .memoedit import memoedit
from .memfile import decode_mem, encode_mem
from .numeric import FormattedNumber, NUMERIC_TYPES, number_text, parse_number, picture_number, rounded_number
from .oop import Decision, Desktop, Message, OopObject, OopSystem, PromptMenu, Window, input_box, yes_no
from .dio52 import DIO_PRG_PROFILES, DIO_PROFILES, show_scoreboard
from .dio_support import DIO_RUNTIME, descend
from .reicom import REICOM_FUNCTIONS, REICOM_REFERENCES
from .rdd_info import RDD_INFO_FUNCTIONS
from .rdd_orders import ORDER_FUNCTIONS
from .rcoop import RCOOP_FUNCTIONS, RCOOP_LINK_NAMES, RCOOP_REFERENCES
from .rcoop_errors import handle_error as rcoop_error_handler
from .oop_library import OOP_FUNCTIONS, OOP_REFERENCE_FUNCTIONS
from .oop_system import system_option
from .objectdb import OBJECTDB_FUNCTIONS, release_user
from .printer import Printer
from .print_forms import LabelLayout, ReportLayout
from .terminal import GraphicsPointer, KEY_CODES, Terminal, color_attribute
from .tool_settings import TOOLS_SETTINGS, ToolsSettings, device_switch
from .tool_printer import PRINTER_FUNCTIONS
from .tool_fat import disk_check, set_volume
from .tool_drives import physical_disks
from .tool_math import TRIGONOMETRY, ToolsRandom, Trigonometry
from .tool_conversions import DosClock
from .tool_screen import SCREEN_FUNCTIONS, display_box, screen_file
from .syntax import CompileError
from .superclass import SUPERCLASS_FUNCTIONS, SuperBlock, SuperClasses, SuperObject
from .storage import atomic_write
from .tool_system import (
    SystemTools, change_disk, disk_capacity, disk_name, disk_type, drive_type, floppy_type,
    environment_text, file_handle_limit, get_country, get_environment, logical_disks, net_disk, os_version,
    volume_serial,
)
from .tpc import TPC_FUNCTIONS, file_select


class RuntimeFault(Exception):
    pass


class OperandFault(RuntimeFault):
    pass


class SequenceBreak(Exception):
    pass


class ProgramQuit(Exception):
    pass


class ProgramAbort(Exception):
    pass


class ClipperError:
    def __init__(self, **properties):
        self.properties = {
            "ARGS": None, "CARGO": None, "CANDEFAULT": False, "CANRETRY": False, "CANSUBSTITUTE": False,
            "DESCRIPTION": "", "FILENAME": "", "OPERATION": "", "SUBSYSTEM": "",
            "GENCODE": 0, "OSCODE": 0, "SUBCODE": 0, "SEVERITY": 0, "TRIES": 0,
        }
        self.properties.update(properties)

    def get(self, name):
        return self.properties[name]

    def set(self, name, value):
        self.get(name)
        self.properties[name] = value

    def send(self, name, args):
        if len(args) > 1:
            raise RuntimeFault(f"Too many arguments for error property {name}")
        if args:
            self.set(name, args[0])
        return self.get(name)


@dataclass
class Cell:
    value: object = None

    def assign(self, value):
        self.value = character_value(value)
        return self.value


@dataclass
class Accessor:
    load: object
    store: object

    @property
    def value(self):
        return self.load()

    @value.setter
    def value(self, value):
        self.store(value)

    def assign(self, value):
        self.store(value)
        return value


class SetterResultReference(Accessor):
    def assign(self, value):
        return self.store(value)


@dataclass
class Block:
    parameters: list
    code: list
    locals: dict


BINARY_OPERATORS = {
    "ADD": operator.add, "SUBTRACT": operator.sub, "LESS": operator.lt, "GREATER": operator.gt,
    "LESS_EQUAL": operator.le, "GREATER_EQUAL": operator.ge, "MULTIPLY": operator.mul,
    "DIVIDE": operator.truediv, "MODULO": operator.mod, "POWER": operator.pow,
}
RELATIONAL = {"LESS", "GREATER", "LESS_EQUAL", "GREATER_EQUAL"}
OPERATOR_ERRORS = {
    "EQUAL": ("==", 1070), "COMPARE": ("=", 1071), "NOT_EQUAL": ("<>", 1072),
    "LESS": ("<", 1073), "LESS_EQUAL": ("<=", 1074), "GREATER": (">", 1075),
    "GREATER_EQUAL": (">=", 1076), "ADD": ("+", 1081), "SUBTRACT": ("-", 1082),
    "MULTIPLY": ("*", 1083), "DIVIDE": ("/", 1084), "MODULO": ("%", 1085),
    "POWER": ("^", 1088), "CONTAINS": ("$", 1109),
}


def binary(opcode, left, right, exact, places=2):
    numeric = type(left) in NUMERIC_TYPES and type(right) in NUMERIC_TYPES
    if opcode in ("EQUAL", "COMPARE", "NOT_EQUAL"):
        if isinstance(left, str) and isinstance(right, str):
            if opcode == "EQUAL":
                equal = left == right
            elif exact:
                equal = left.rstrip(" ") == right.rstrip(" ")
            else:
                equal = left.startswith(right)
        else:
            equal = (numeric or type(left) is type(right)) and left == right
        return not equal if opcode == "NOT_EQUAL" else equal
    if isinstance(left, ClipperDate) and isinstance(right, ClipperDate):
        if opcode == "SUBTRACT":
            return left.julian - right.julian
        if opcode in RELATIONAL:
            return BINARY_OPERATORS[opcode](left, right)
    if isinstance(left, ClipperDate) and type(right) in NUMERIC_TYPES:
        if opcode == "ADD":
            return left.offset(right)
        if opcode == "SUBTRACT":
            return left.offset(-right)
    if opcode == "ADD" and type(left) in NUMERIC_TYPES and isinstance(right, ClipperDate):
        return right.offset(left)
    if isinstance(left, str) and isinstance(right, str):
        if opcode == "ADD":
            return left + right
        if opcode == "SUBTRACT":
            prefix = left.rstrip(" ")
            return prefix + right + " " * (len(left) - len(prefix))
        if opcode == "CONTAINS":
            return left in right
        if opcode in RELATIONAL:
            if exact:
                left, right = left.rstrip(" "), right.rstrip(" ")
            else:
                left = left[:len(right)]
            return BINARY_OPERATORS[opcode](left.encode("cp437"), right.encode("cp437"))
    if numeric:
        if opcode in ("DIVIDE", "MODULO", "POWER"):
            # Decimal division and remainder preserve Clipper's signed numeric semantics.
            left, right = Decimal(left), Decimal(right)
        if opcode in BINARY_OPERATORS:
            try:
                result = BINARY_OPERATORS[opcode](left, right)
                if opcode == "DIVIDE" and result != result.to_integral_value():
                    return FormattedNumber(result, places)
                return result
            except DecimalException as exc:
                raise RuntimeFault(f"Numeric error for {opcode}") from exc
    raise OperandFault(f"Invalid operands for {opcode}")


def require_number(value):
    if type(value) not in NUMERIC_TYPES:
        raise RuntimeFault("Expected a numeric value")
    return value


def require_logical(value):
    if type(value) is not bool:
        raise RuntimeFault("Expected a logical value")
    return value


def clipper_object(value):
    if not isinstance(value, (TBrowse, TBColumn, ClipperError, OopObject)):
        raise RuntimeFault("Expected a Clipper object with messages")
    return value


AREA_REQUIRED = {"DBAPPEND", "DBSKIP", "DBGOTOP", "DBGOBOTTOM", "DBSEEK"}
EMPTY_AREA_QUERIES = {"FIELDGET", "FIELDPOS"}
TOOLS_LOGICAL_OPTIONS = {
    "CSETALTE": 18, "CSETBELL": 26, "CSETCONF": 27, "CSETCONS": 17,
    "CSETDELE": 11, "CSETDELI": 33, "CSETESCA": 28, "CSETEXAC": 1,
    "CSETEXCL": 8, "CSETFIXE": 2, "CSETINTE": 31, "CSETPRIN": 23,
    "CSETSCOR": 32, "CSETSOFT": 9, "CSETUNIQ": 10, "CSETWRAP": 35,
}
TOOLS_PROFILE_OPTIONS = {
    0: 18, 1: 26, 4: 27, 5: 17, 7: 11, 8: 33, 10: 28, 11: 1, 12: 8,
    13: 2, 14: 29, 15: 31, 16: 23, 17: 32, 18: 9, 19: 10, 20: 35,
}
TOOLS_PROFILE_DEFAULT = "000001100010100101000"




class Runtime:
    def __init__(self, program, terminal=None, *, debugger=None, program_path=None, program_arguments=()):
        if (not isinstance(program, dict) or program.get("format") != FORMAT
                or program.get("version") not in range(1, FORMAT_VERSION + 1)):
            raise RuntimeFault("Unsupported bytecode format or version")
        self.routines = program["routines"]
        self.debugger = debugger
        self.inspection_steps = None
        self.entry = program["entry"]
        self.program_path = Path(program_path or self.entry)
        self.library_profile = (program.get("library_profile") or os.environ.get("PLYPPER_LIBRARY_PROFILE", "")).casefold()
        self.dio_colors = {}
        self.library_overrides = {
            profile: {name[:10]: name for name in self.routines if name[:10] in link_names}
            for profile, link_names in (
                ("rcoop", RCOOP_LINK_NAMES), ("reicom", REICOM_FUNCTIONS),
                *((key, functions.keys() | REICOM_FUNCTIONS.keys() | {"SWITCHCOLO"})
                  for key, functions in DIO_PROFILES.items()),
            )
        }
        if program.get("library_profile") in DIO_PROFILES:
            self.library_overrides[self.library_profile].update(
                (name[:10], name) for name in self.routines if not name.startswith("@"))
        self.oop_installed_desktop = os.environ.get("PLYPPER_OOP_DESKTOP", "").casefold() == "installed"
        self.program_arguments = program_arguments
        self.cancel_enabled = True
        self.printer = Printer(self.program_path)
        self.printer_output = False
        self.console_output = True
        self.alternate_output = False
        self.alternate_file = None
        self.extra_output = False
        self.extra_file = None
        self.extra_filename = ""
        self.initializers = program.get("initializers", ())
        self.init_procedures = program.get("init_procedures", ())
        self.exit_procedures = program.get("exit_procedures", ())
        self.private = []
        self.argument_counts = []
        self.public = {}
        self.variable_symbols = set(program.get("variable_symbols", ()))
        self.statics = {}
        self.classes = {}
        self.classy_enabled = (self.library_profile == "objectdb"
                              or program.get("classy", program["version"] in (2, 3)))
        self.legacy_shared_storage = program["version"] < 5
        self.classy_object = ClassDefinition("Object", (), {}, {}, handle=13)
        self.class_metaclass = ClassDefinition("Class", (self.classy_object,), {}, {}, handle=1)
        self.scalar_base = ClassDefinition("ScalarObject", (self.classy_object,), {}, {}, handle=5)
        self.scalar_classes = {kind: ClassDefinition(name, (self.scalar_base,), {}, {}, handle=handle)
                               for kind, (name, handle) in SCALAR_CLASSES.items()}
        self.symbol_class = ClassDefinition("Symbol", (self.classy_object,), {}, {}, handle=16)
        self.class_sender = None
        self.native_classes = {
            name: ClassDefinition(name, (self.classy_object,), {}, {}, handle=handle)
            for name, handle in (("ERROR", 17), ("GET", 18), ("TBCOLUMN", 19), ("TBROWSE", 20))
        }
        self.next_class_handle = 21
        self.superclasses = SuperClasses(self.eval)
        self.tools_settings = ToolsSettings()
        self.files = FileHandles(self.tools_settings.record_error)
        self.dbx_stores = DbxStores()
        self.file_search = FileSearch(self.tools_settings.record_error)
        self.file_copies = FileCopies(self.tools_settings.record_error)
        self.directories = DirectoryTools()
        self.system = SystemTools()
        self.errorlevel = 0
        self.network_error = False
        self.error_handler = Block(["ERROR"], [["GET_LOCAL", "ERROR"], ["RAISE_ERROR"]], {})
        self.exact = False
        self.fixed = False
        self.optimize = True
        self.decimal_places = 2
        self.suppress_tool_return = False
        self.work_areas = WorkAreas(self.compile_index_expression,
                                    linked_drivers=program.get("rdd_requests", ()),
                                    default_rdd_startup=program.get("rdd_default_startup", True),
                                    file_handles=self.files)
        self.dates = DateSettings()
        self.dos_clock = DosClock()
        self.tools_share = 0
        self.tools_functions = TOOLS_FUNCTIONS
        if os.environ.get("PLYPPER_CT_LIBRARY", "").upper() in ("CT53", "CT53.LIB"):
            # Tools 3.0b swapped the names of the two hex conversion routines.
            self.tools_functions = {**TOOLS_FUNCTIONS, "HEXTOSTR": ct53_hex_bytes,
                                    "STRTOHEX": TOOLS_FUNCTIONS["HEXTOSTR"]}
        self.tools_search = Search()
        self.trigonometry = Trigonometry()
        self.tools_random = ToolsRandom()
        self.wait_period_deadline = 0.0
        self.tokens = TokenEnvironment()
        self.tools_count = 0
        self.tools_profile = TOOLS_PROFILE_DEFAULT
        self.terminal = Terminal() if terminal is None else terminal
        if self.library_profile == "oop":
            self.terminal.typeahead = 15
        self.terminal.local_now = self.dos_clock.now
        self.event_mask = 128
        self.mouse_pointer = None
        self.basecls_mouse = BaseMouse() if self.library_profile == "basecls" else None
        if self.basecls_mouse is not None and program.get("basecls_mouse"):
            enable_driver(self)
        self.video_surface = None
        self.flipper = None
        self.keys = self.terminal.tools_keyboard
        self.keys.call_trap = self.invoke
        self.input_sites = {id(routine["code"]): (name, routine["input_lines"])
                            for name, routine in self.routines.items() if "input_lines" in routine}
        self.keys.legacy = program.get("s87_keys", False)
        self.error_frames = []
        self.error_lines = {id(r["code"]): {int(pc): line for pc, line in r["error_lines"].items()}
                            for r in self.routines.values() if "error_lines" in r}
        self.current_routine = ""
        self.input_site = ("", 0, 0)
        self.input_started = False
        self.tools_key_names = {}
        self.tools_key_symbols = tuple(self.routines)
        self.key_bindings = {}
        self.form = Form(self.terminal, self.eval, self.dates, self.key_bindings.get)
        self.screen_buffer = None
        self.format_procedure = None

    def run(self):
        try:
            try:
                for routine in self.initializers:
                    self.invoke(routine, [])
                for routine in self.init_procedures:
                    self.invoke(routine, self.program_arguments)
                try:
                    self.invoke(self.entry, self.program_arguments)
                except SequenceBreak:
                    pass
            except ProgramQuit:
                pass
            for routine in self.exit_procedures:
                try:
                    self.invoke(routine, [])
                except ProgramQuit:
                    continue
            release_user(self)
            self.work_areas.close_all()
            if self.keys.quit_file:
                name = self.keys.quit_name or self.program_path.with_suffix(".Q").name
                atomic_write(self.work_areas.paths.location(name, ""), self.keys.history_bytes())
            return self.errorlevel
        except ProgramAbort:
            return 1
        finally:
            try:
                try:
                    release_user(self)
                finally:
                    self.work_areas.close_all(flush=False)
                try:
                    if self.flipper is not None:
                        self.flipper.close()
                finally:
                    self.terminal.close()
                    self.files.close_all()
                    self.dbx_stores.close_all()
                    self.file_copies.close()
            finally:
                try:
                    self.printer.close()
                finally:
                    try:
                        try:
                            self.set_output_file(19, "")
                        finally:
                            self.set_output_file(22, "")
                    finally:
                        self.directories.restore()

    def invoke(self, name, args):
        if name not in self.routines and self.library_profile in self.library_overrides:
            name = self.library_overrides[self.library_profile].get(name[:10], name)
        if name in self.routines:
            routine = self.routines[name]
            pending = len(self.superclasses.building)
            previous, self.current_routine = self.current_routine, name
            if self.error_lines:
                self.error_frames.append([name.split(":")[-1][:10], 0])
            try:
                return character_value(self.execute(routine["code"], routine["parameters"], args, {}))
            except BaseException:
                del self.superclasses.building[pending:]
                raise
            finally:
                self.current_routine = previous
                if self.error_lines:
                    self.error_frames.pop()
        values = [arg.value if isinstance(arg, Cell) else arg for arg in args]
        if name == "DATATYPE":
            argument = args[0] if args else None
            value = values[0] if values else None
            code = {"C": 1, "M": 1, "N": 2, "L": 4, "D": 8, "A": 512}.get(self.valtype(value), 0)
            return code | (32 if isinstance(argument, Cell) else 0)
        if name == "FREAD":
            return self.fread(values[0], args[1], values[2])
        if name == "STRSWAP":
            if len(values) >= 2 and isinstance(values[0], str) and isinstance(values[1], str):
                left, right = values[:2]
                width = min(len(left), len(right))
                if isinstance(args[0], Cell):
                    args[0].value = right[:width] + left[width:]
                if isinstance(args[1], Cell):
                    args[1].value = left[:width] + right[width:]
            return ""
        if name == "TOKENINIT":
            cell = args[0] if args and isinstance(args[0], Cell) else None
            initialized = self.tokens.initialize(cell.value if cell is not None else None, *values[1:])
            if initialized:
                cell.value = self.tokens.text
            return initialized
        if self.library_profile == "objectdb" and name in OBJECTDB_FUNCTIONS:
            return OBJECTDB_FUNCTIONS[name](self, *args)
        if self.library_profile == "basecls" and name in BASECLS_FUNCTIONS:
            return BASECLS_FUNCTIONS[name](self, *args)
        if name in SUPERCLASS_FUNCTIONS:
            return SUPERCLASS_FUNCTIONS[name](self.superclasses, *values)
        if name == "SUPERBLOCK":
            block = self.superclass_block(*values[:2])
            if block is None:
                return values[2] if len(values) > 2 else None
            if len(args) > 2 and isinstance(args[2], Cell):
                args[2].value = block
            return block
        if name == "EVAL" and values and isinstance(values[0], SuperBlock):
            return self.eval(values[0], *args[1:])
        if name == "TRANSDB" and args and isinstance(args[0], Cell):
            return TPC_FUNCTIONS[name](self, *values, reference=args[0])
        if self.library_profile == "oop" and name == "SET":
            return system_option(self, *values)
        if self.library_profile == "dio4cl52" and name == "_PLYPPER_DIO52_SCOREBOARD":
            return show_scoreboard(self)
        if self.library_profile in DIO_PROFILES and name in DIO_RUNTIME:
            return DIO_RUNTIME[name](self, *values)
        dio = DIO_PROFILES.get(self.library_profile)
        if dio is not None and name in dio:
            return dio[name](self, *(args if name in ("OPENWIN", "ZEROTRIM", "ZERORTRIM") else values))
        if (self.library_profile == "reicom" or self.library_profile in DIO_PROFILES) and name in REICOM_FUNCTIONS:
            return REICOM_FUNCTIONS[name](self, *(args if name in REICOM_REFERENCES else values))
        if self.library_profile == "rcoop" and name in RCOOP_FUNCTIONS:
            return RCOOP_FUNCTIONS[name](self, *(args if name in RCOOP_REFERENCES else values))
        if self.library_profile == "oop" and name in OOP_FUNCTIONS:
            function = OOP_FUNCTIONS[name]
        elif self.library_profile == "tpc" and name in TPC_FUNCTIONS:
            function = TPC_FUNCTIONS[name]
        elif self.library_profile == "extend" and name in EXTEND_OVERRIDES:
            function = EXTEND_OVERRIDES[name]
        else:
            function = BUILTINS.get(name)
        if function is not None:
            use_references = name in OOP_REFERENCE_FUNCTIONS and function is OOP_FUNCTIONS.get(name)
            result = function(self, *(args if use_references else values))
            if name in ("UPRIGHT", "DELEXT") and function is TPC_FUNCTIONS.get(name) and args and isinstance(args[0], Cell):
                args[0].value = result
            return result
        if name in FLIPPER_FUNCTIONS:
            if self.flipper is None:
                self.flipper = Flipper(self.terminal, self.printer)
                if "ENTER_PNT" in self.routines:
                    self.flipper.enter_point = lambda: self.invoke("ENTER_PNT", [])
            if name in FLIPPER_REFERENCE_FUNCTIONS:
                references = {i: arg for i, arg in enumerate(args) if isinstance(arg, Cell)}
                return FLIPPER_FUNCTIONS[name](self.flipper, *values, references=references)
            return FLIPPER_FUNCTIONS[name](self.flipper, *values)
        if name in AREA_REQUIRED and self.work_areas.current.table is None:
            self.signal_error(name, 2001, description="Workarea not in use", gencode=35,
                              subsystem="DBCMD", substitute=False, default=True)
            return False
        if name in EMPTY_AREA_QUERIES and self.work_areas.current.table is None:
            return None
        if name in DATABASE_FUNCTIONS:
            area = self.work_areas.current
            if name == "DBAPPEND" and area.driver == "DBFBLOB":
                return self.signal_error("", 0, description="Operation not supported", gencode=30,
                                         subsystem=area.driver, substitute=False)
            if name == "DBCREATEINDEX" and area.driver == "DBFNDX" and len(values) > 4 and values[4]:
                return self.signal_error("", 0, description="Operation not supported", gencode=30,
                                         subsystem=area.driver, substitute=False)
            result = DATABASE_FUNCTIONS[name](area, *values)
            if name == "DBAPPEND":
                self.network_error = False
            return result
        if name in WORK_AREA_FUNCTIONS:
            return WORK_AREA_FUNCTIONS[name](self.work_areas, *values)
        if name in TRIGONOMETRY:
            return self.trigonometry.evaluate(name, self.decimal_places, values)
        if name in ("BOM", "EOM", "BOQ", "EOQ", "BOY", "EOY", "DOY", "QUARTER",
                    "ISLEAP", "WEEK", "WOM", "LASTDAYOM", "ADDMONTH"):
            if name == "ADDMONTH" and len(values) == 1 and type(values[0]) in NUMERIC_TYPES:
                values.insert(0, self.dos_clock.date())
            elif not values:
                values.append(self.dos_clock.date())
            elif values[0] is None:
                values[0] = self.dos_clock.date()
        if name in self.tools_functions:
            result = self.tools_functions[name](*values)
            reference = TOOLS_REFERENCE_ARGUMENTS.get(name)
            if isinstance(result, str) and (name == "COMPLEMENT" or
                                            (name == "BLANK" and len(values) > 1 and values[1] is True)):
                reference = 0
            if reference is not None and reference < len(args) and isinstance(args[reference], Cell):
                args[reference].value = result
                return None if self.suppress_tool_return else result
            return result
        if name in SEARCH_FUNCTIONS:
            return SEARCH_FUNCTIONS[name](self.tools_search, *values)
        if name in SCREEN_FUNCTIONS:
            return SCREEN_FUNCTIONS[name](self.terminal, *values)
        raise RuntimeFault(f"Unresolved symbol: {name}")

    def find_memvar(self, name):
        for frame in reversed(self.private):
            if name in frame:
                return frame[name]
        return self.public.get(name)

    def release_memvar(self, name):
        for frame in reversed(self.private):
            if name in frame:
                del frame[name]
                return
        self.public.pop(name, None)

    def clear_memory(self):
        for frame in self.private:
            frame.clear()
        for name in tuple(self.public):
            if not name.startswith("@static:"):
                del self.public[name]

    def save_memory(self, name, pattern, exclude, hidden=()):
        values = {key: cell.value for key, cell in self.public.items() if not key.startswith("@static:")}
        for frame in self.private:
            values.update((key, cell.value) for key, cell in frame.items())
        hidden = set(hidden)
        selected = {key: value for key, value in values.items()
                    if key not in hidden and fnmatchcase(key, pattern.upper()) != exclude}
        atomic_write(self.work_areas.paths.location(name, ".MEM"), encode_mem(selected))

    def restore_memory(self, name, additive):
        path = self.work_areas.paths.location(name, ".MEM", search=True)
        values = decode_mem(path.read_bytes())
        if not additive:
            self.clear_memory()
        for key, value in values.items():
            self.set_memvar(key, value)

    def memvar(self, name):
        cell = self.find_memvar(name)
        if cell is None:
            raise RuntimeFault(f"Undefined memory variable: {name}")
        return cell

    def ensure_memvar(self, name):
        cell = self.find_memvar(name)
        if cell is None:
            cell = self.private[-1][name] = Cell()
        return cell

    def set_memvar(self, name, value):
        self.ensure_memvar(name).assign(value)

    @staticmethod
    def variable_block(function, *arguments):
        instructions = [["CONST", argument] for argument in arguments]
        instructions.extend((["GET_LOCAL", "VALUE"], ["CALL", function, len(arguments) + 1], ["RETURN"]))
        return Block(["VALUE"], instructions, {})

    def field_block(self, name=None, *_):
        return self.make_field_block(name, None)

    def field_work_area_block(self, name=None, number=None, *_):
        if type(number) in NUMERIC_TYPES and (area := int(number) & 0xFFFF):
            return self.make_field_block(name, area)
        return None

    def make_field_block(self, name, number):
        if isinstance(name, str):
            name = name.rstrip(" ").upper()
            if (name in self.variable_symbols or name in self.work_areas.field_symbols
                    or self.find_memvar(name) is not None):
                return self.variable_block("_PLYPPER_FIELD_BLOCK_VALUE", name, number)
        return None

    def memvar_block(self, name=None, *_):
        if isinstance(name, str):
            name = name.rstrip(" ").upper()
            if self.find_memvar(name) is not None:
                return self.variable_block("_PLYPPER_MEMVAR_BLOCK_VALUE", name)
        return None

    def missing_block_variable(self, name):
        self.signal_error(name, 1003, description="Variable does not exist", gencode=14,
                          substitute=False, retry=True)

    def field_block_value(self, name, number, value):
        areas = self.work_areas
        previous = areas.selected
        if number is not None:
            areas.selected = number
        try:
            while True:
                area = areas.areas.get(areas.selected)
                if area is not None and area.table is not None and (position := area.field_pos(name)):
                    if value is None:
                        return area.field_get(position)
                    self.put_field(area, position, value)
                    return value
                self.missing_block_variable(name)
        finally:
            if number is not None:
                areas.selected = previous

    def memvar_block_value(self, name, value):
        if value is not None:
            self.set_memvar(name, value)
            return value
        while (cell := self.find_memvar(name)) is None:
            self.missing_block_variable(name)
        return cell.value

    def field_reference(self, alias, name):
        area = self.work_areas.field_area(alias)
        return self.area_field_reference(area, area.field_pos(name))

    def area_field_reference(self, area, number):
        return Accessor(lambda: area.field_get(number), lambda value: self.put_field(area, number, value))

    def evaluate_macro(self, text):
        if not isinstance(text, str):
            raise RuntimeFault("A runtime macro requires character input")
        try:
            code = compile_macro(text)
        except CompileError as exc:
            raise RuntimeFault(f"Invalid runtime macro: {exc.diagnostic.message}") from exc
        return self.execute(code, [], [], {})

    def index_expression_block(self, text):
        try:
            return Block([], compile_macro(text), {})
        except CompileError as exc:
            raise RuntimeFault(f"Invalid index key expression: {text}") from exc

    def compile_index_expression(self, area, text, block):
        if block is None:
            block = self.index_expression_block(text)

        def evaluate():
            previous, self.work_areas.selected = self.work_areas.selected, area
            try:
                return self.eval(block)
            finally:
                self.work_areas.selected = previous

        return evaluate

    def assign_macro(self, text, value):
        if not isinstance(text, str):
            raise RuntimeFault("A runtime macro assignment requires a character name")
        try:
            tokens = macro_tokens(text)
            first = tokens.take("name")
            if tokens.accept("->"):
                alias, name = first, tokens.take("name")
            else:
                alias, name = "MEMVAR", first
            tokens.finish()
        except CompileError as exc:
            raise RuntimeFault("A runtime macro assignment requires a variable or field name") from exc
        if alias in ("M", "MEMVAR"):
            self.set_memvar(name, value)
        else:
            self.work_areas.field_put(alias, name, value)

    def get_list(self, locals_):
        cell = locals_.get("GETLIST") or self.find_memvar("GETLIST")
        if cell is None:
            return self.form.gets
        if not isinstance(cell.value, list):
            raise RuntimeFault("GETLIST must be an array")
        return cell.value

    def clear_gets(self, locals_):
        cell = locals_.get("GETLIST") or self.find_memvar("GETLIST")
        if cell is None:
            self.form.gets = []
        else:
            cell.value = []
        self.form.clear_read()

    def range_check(self, field, unused, low, high):
        if not field.get("CHANGED"):
            return True
        value = field.cell.value
        if self.apply_binary("GREATER_EQUAL", value, low) and self.apply_binary("LESS_EQUAL", value, high):
            return True
        if self.form.scoreboard:
            first, last = self.display_value(low).lstrip(), self.display_value(high).lstrip()
            self.form.show_range_message(f"Range: {first} - {last}")
        return False

    def read_get_fields(self, fields, save=False):
        if self.inspection_steps is not None:
            raise RuntimeFault("Class(y) inspector methods cannot read keyboard input")
        insert_indicator = self.library_profile in DIO_PRG_PROFILES
        with self.keys.input_mode(4):
            if any(isinstance(field, ClassInstance) for field in fields):
                bound = [field.native if isinstance(field, ClassInstance) else field for field in fields]
                self.form.read(bound, save=save, insert_indicator=insert_indicator)
                if not bound:
                    fields.clear()
            else:
                self.form.read(fields, save=save, insert_indicator=insert_indicator)
        if self.library_profile == "dioclip5":
            return self.form.updated

    def execute(self, code, parameters, args, captured):
        locals_ = captured.copy()
        for index, name in enumerate(parameters):
            argument = args[index] if index < len(args) else None
            locals_[name] = argument if isinstance(argument, Cell) else Cell(argument)
        private = {}
        self.private.append(private)
        frame = self.debugger.enter(code, locals_) if self.debugger else None
        self.argument_counts.append(len(args))
        try:
            return self.execute_frame(code, locals_, private, args)
        finally:
            self.argument_counts.pop()
            if self.debugger:
                self.debugger.leave(frame)
            self.private.pop()

    def execute_frame(self, code, locals_, private, args, *, begin=0, limit=None, stack=None, last_call=None):
        if last_call is None and self.library_profile in DIO_PROFILES:
            last_call = Cell()
        if stack is None:
            stack = []
        pc = begin
        previous_call_line = 0
        caller, input_lines = self.input_sites.get(id(code), ("", {}))
        error_lines = self.error_lines.get(id(code))
        instruction_limit = len(code) if limit is None else limit
        while 0 <= pc < instruction_limit:
            if self.inspection_steps is not None:
                self.inspection_steps -= 1
                if self.inspection_steps < 0:
                    raise RuntimeFault("Class(y) inspector method exceeded its instruction limit")
            if self.debugger:
                self.debugger.instruction(code, pc)
            if error_lines and pc in error_lines and self.error_frames:
                self.error_frames[-1][1] = error_lines[pc]
            opcode, *operands = code[pc]
            pc += 1
            match opcode:
                case "CONST":
                    stack.append(operands[0])
                case "MAKE_CLASS":
                    stack.append(self.make_class(id(code), *operands))
                case "DECIMAL":
                    stack.append(Decimal(operands[0]))
                case "LOCAL":
                    locals_[operands[0]] = Cell()
                case "STATIC":
                    name, after_init = operands
                    key = (id(code), name)
                    if key in self.statics:
                        locals_[name] = self.statics[key]
                        pc = after_init
                    else:
                        locals_[name] = self.statics[key] = Cell()
                case "REF_LOCAL":
                    stack.append(locals_[operands[0]])
                case "REF_ASSIGN_MEMVAR":
                    stack.append(self.ensure_memvar(operands[0]))
                case "GET_LOCAL":
                    stack.append(locals_[operands[0]].value)
                case "SET_LOCAL":
                    locals_[operands[0]].assign(stack.pop())
                case "PRIVATE":
                    private[operands[0]] = Cell()
                case "PUBLIC":
                    self.public.setdefault(operands[0], Cell(False))
                case "FILE_STATIC_SLOT":
                    self.public.setdefault(operands[0], Cell())
                case "SET_PUBLIC":
                    self.public[operands[0]].assign(stack.pop())
                case "PARAMETERS":
                    for index, name in enumerate(operands[0]):
                        argument = args[index] if index < len(args) else None
                        private[name] = argument if isinstance(argument, Cell) else Cell(argument)
                case "RELEASE":
                    self.release_memvar(operands[0])
                case "RELEASE_PATTERN":
                    pattern = stack.pop().upper()
                    names = set(self.public).union(*self.private)
                    for name in names:
                        if not name.startswith("@static:") and fnmatchcase(name, pattern) != operands[0]:
                            self.release_memvar(name)
                case "RELEASE_DYNAMIC":
                    self.release_memvar(stack.pop().upper())
                case "DECLARE_DYNAMIC":
                    value = stack.pop()
                    name = stack.pop().upper()
                    frame = self.public if operands[0] == "PUBLIC" else private
                    if operands[0] == "PUBLIC" and name in frame:
                        if len(operands) == 1 or operands[1]:
                            frame[name].value = value
                    else:
                        frame[name] = Cell(value)
                case "REF_MACRO":
                    name = stack.pop()
                    stack.append(Accessor(lambda n=name: self.evaluate_macro(n),
                                          lambda value, n=name: self.assign_macro(n, value)))
                case "GET_MEMVAR" | "REF_MEMVAR":
                    cell = self.memvar(operands[0])
                    stack.append(cell.value if opcode == "GET_MEMVAR" else cell)
                case "GET_NAME" | "DO_REF_NAME" | "REF_ASSIGN_NAME":
                    name = operands[0]
                    area = self.work_areas.current
                    field = area.field_pos(name) if area.table is not None else 0
                    if field:
                        stack.append(self.area_field_reference(area, field) if opcode == "REF_ASSIGN_NAME"
                                     else area.field_get(field))
                    elif opcode == "REF_ASSIGN_NAME":
                        stack.append(self.ensure_memvar(name))
                    else:
                        cell = self.memvar(name)
                        stack.append(cell if opcode == "DO_REF_NAME" else cell.value)
                case "GET_FIELD":
                    stack.append(self.work_areas.field_get(*operands))
                case "REF_FIELD":
                    stack.append(self.field_reference(*operands))
                case "GET_SELECTED_FIELD" | "REF_SELECTED_FIELD":
                    target = self.field_reference(stack.pop(), operands[0])
                    stack.append(target if opcode == "REF_SELECTED_FIELD" else target.value)
                case "EVAL_AREA":
                    selector, body = operands
                    if selector is None:
                        selector = stack.pop()
                    previous = self.work_areas.selected
                    self.work_areas.selected = self.work_areas.area_number(selector)
                    try:
                        value = self.execute_frame(body, locals_, private, [])
                    finally:
                        self.work_areas.selected = previous
                    stack.append(value)
                case "SET_FIELD":
                    alias, name = operands
                    area = self.work_areas.field_area(alias)
                    self.put_field(area, area.field_pos(name), stack.pop())
                case "GET_DYNAMIC_FIELD" | "REF_DYNAMIC_FIELD":
                    alias, = operands
                    field = stack.pop()
                    if not isinstance(field, str):
                        raise RuntimeFault("A dynamic field name requires a character value")
                    if alias in ("M", "MEMVAR"):
                        target = self.memvar(field.upper())
                    else:
                        target = self.field_reference(alias, field)
                    stack.append(target if opcode == "REF_DYNAMIC_FIELD" else target.value)
                case "SET_MEMVAR":
                    self.set_memvar(operands[0], stack.pop())
                case "MACRO_EVAL":
                    stack.append(self.evaluate_macro(stack.pop()))
                case "MACRO_STORE":
                    value = stack.pop()
                    self.assign_macro(stack.pop(), value)
                case ("ADD" | "SUBTRACT" | "LESS" | "LESS_EQUAL" | "GREATER" | "GREATER_EQUAL"
                      | "MULTIPLY" | "DIVIDE" | "MODULO" | "POWER" | "CONTAINS"
                      | "EQUAL" | "COMPARE" | "NOT_EQUAL"):
                    right, left = stack.pop(), stack.pop()
                    stack.append(self.apply_binary(opcode, left, right))
                case "RAISE_ERROR":
                    error = stack.pop()
                    description = self.get_member(error, "DESCRIPTION")
                    if self.library_profile == "oop" and isinstance(error, ClipperError) and error.get("SUBSYSTEM"):
                        raise RuntimeFault(f"Error {error.get('SUBSYSTEM')}/{error.get('SUBCODE')}  "
                                           f"{description}: {error.get('OPERATION')}")
                    raise RuntimeFault(description)
                case "NEGATE":
                    value = stack.pop()
                    stack.append(-value if type(value) in NUMERIC_TYPES else self.signal_error("-", 1080, [value]))
                case "CHECK_NUMBER":
                    require_number(stack[-1])
                case "CHECK_LOGICAL":
                    # Older bytecode emitted this after the right side of AND/OR.
                    pass
                case "NOT":
                    value = stack.pop()
                    stack.append(not value if type(value) is bool else self.signal_error(".NOT.", 1077, [value]))
                case "FOR_TEST":
                    step = require_number(stack.pop())
                    end = require_number(stack.pop())
                    counter = require_number(stack.pop())
                    stack.append(counter >= end if step < 0 else counter <= end)
                case "CLOSURE":
                    parameters, body = operands
                    stack.append(Block(parameters, body, locals_.copy()))
                case "ARRAY" | "CALL" | "CALL_DYNAMIC" | "CALL_MEMBER" | "CALL_SUPER" | "CALL_METHOD":
                    count = operands[-1]
                    start = len(stack) - count
                    arguments = stack[start:]
                    del stack[start:]
                    if opcode == "ARRAY":
                        stack.append([character_value(value) for value in arguments])
                    elif opcode == "CALL":
                        if input_lines:
                            line = input_lines.get(str(pc - 1), 0)
                            self.input_site = (caller, line, previous_call_line)
                            previous_call_line = line
                        stack.append(self.invoke(operands[0], arguments))
                    elif opcode == "CALL_DYNAMIC":
                        name = stack.pop()
                        if not isinstance(name, str):
                            raise RuntimeFault("A dynamic procedure name requires a character value")
                        stack.append(self.invoke(name.strip().upper(), arguments))
                    elif opcode == "CALL_SUPER":
                        self.call_super_method(locals_["SELF"].value, locals_["@CLASS"], operands[0], arguments)
                    elif opcode == "CALL_METHOD":
                        stack.append(self.run_method(locals_["SELF"].value, locals_["@CLASS"].value,
                                                     operands[0], arguments))
                    else:
                        if input_lines:
                            self.input_site = (caller, input_lines.get(str(pc - 1), 0), previous_call_line)
                        stack.append(self.get_member(stack.pop(), operands[0], arguments, locals_.get("@CLASS")))
                    # INKEY is a DOS Clipper intrinsic. It preserves the previous function result.
                    if last_call is not None and opcode not in ("ARRAY", "CALL_SUPER") and operands[0] != "INKEY":
                        last_call.value = stack[-1]
                case "GET_MEMBER":
                    stack.append(self.get_member(stack.pop(), operands[0], scope=locals_.get("@CLASS")))
                case "REF_MEMBER":
                    stack.append(self.member_reference(stack.pop(), operands[0], locals_.get("@CLASS")))
                case "SET_MEMBER":
                    value = stack.pop()
                    self.member_reference(stack.pop(), operands[0], locals_.get("@CLASS")).value = value
                case "GET_INDEX":
                    index = stack.pop()
                    array = stack.pop()
                    stack.append(self.array_get(array, index))
                case "REF_INDEX":
                    index = stack.pop()
                    array = stack.pop()
                    stack.append(Accessor(lambda array=array, index=index: self.array_get(array, index),
                                          lambda value, array=array, index=index: self.array_set(array, index, value)))
                case "SET_INDEX":
                    value = stack.pop()
                    index = stack.pop()
                    array = stack.pop()
                    self.array_set(array, index, value)
                case "JUMP":
                    pc = operands[0]
                case "SEQUENCE":
                    recover_at, after = operands
                    depth = len(stack)
                    try:
                        self.execute_frame(code, locals_, private, args, begin=pc, limit=recover_at, stack=stack,
                                           last_call=last_call)
                    except SequenceBreak as signal:
                        del stack[depth:]
                        if recover_at < after:
                            stack.append(signal.args[0])
                        pc = recover_at
                    else:
                        pc = after
                case "SET_SOFTSEEK":
                    self.work_areas.softseek = operands[0]
                case "SET_EXACT":
                    self.exact = operands[0]
                case "SET_READ_OPTION":
                    setting, value = operands
                    if setting == "CONFIRM":
                        self.form.confirm = value
                    elif setting == "ESCAPE":
                        self.form.escape = value
                    elif setting == "SCOREBOARD":
                        self.form.scoreboard = value
                    else:
                        raise RuntimeFault(f"Unknown READ setting: {setting}")
                case "SCREEN_CLEAR":
                    self.terminal.clear()
                case "CLEAR_GETS":
                    self.clear_gets(locals_)
                case "SCREEN_SAY":
                    color = stack.pop() if len(operands) > 1 and operands[1] else None
                    attribute = color_attribute(color) if color is not None else None
                    text = self.display_value(stack.pop())
                    col = int(require_number(stack.pop()))
                    row = int(require_number(stack.pop()))
                    if self.printer.device == "PRINTER":
                        self.printer.put(row, col, text)
                    else:
                        self.terminal.write(row, col, text, attribute)
                        if col + len(text) == self.terminal.column_count and row + 1 < self.terminal.row_count:
                            self.terminal.cursor(row + 1, 0)
                    if operands[0]:
                        stack.extend((row, col + len(text) + 1))
                case "SCREEN_PROMPT":
                    message = stack.pop() if operands and operands[0] else None
                    text = stack.pop()
                    col = int(require_number(stack.pop()))
                    row = int(require_number(stack.pop()))
                    self.form.prompt(row, col, text, message)
                case "SCREEN_MENU":
                    target = stack.pop()
                    with self.keys.input_mode(6):
                        target.value = self.form.menu(target.value)
                case "MAKE_GET" | "MAKE_BOUND_GET":
                    bound = opcode == "MAKE_BOUND_GET"
                    color = stack.pop() if bound and len(operands) > 1 and operands[1] else None
                    when = stack.pop() if bound or (len(operands) > 1 and operands[1]) else None
                    valid = stack.pop()
                    picture = stack.pop()
                    target = stack.pop() if bound else locals_[operands[0]]
                    col = int(require_number(stack.pop()))
                    row = int(require_number(stack.pop()))
                    name = operands[0] if operands else ""
                    self.form.add(self.get_list(locals_), row, col, target, picture, valid, when, name, color)
                case "MAKE_LISTBOX_GET":
                    color, caption, when, valid, items, target = (stack.pop() for _ in range(6))
                    bounds = tuple(int(require_number(value)) for value in stack[-4:])
                    del stack[-4:]
                    if not isinstance(items, list) or not items:
                        self.array_get(items, 1)
                    self.form.add_listbox(self.get_list(locals_), bounds, target, items, valid, when,
                                          operands[0], caption, color)
                case "MAKE_GUI_GET":
                    kind, name, count, settings = operands
                    values = [stack.pop() for _ in settings][::-1]
                    data, target = stack.pop(), stack.pop()
                    bounds = tuple(int(require_number(stack.pop())) for _ in range(count))[::-1]
                    field = GetControl(kind, bounds, target, name, data, dict(zip(settings, values)), self.eval)
                    if field.browse is None:
                        field.paint(self.terminal, field.selected(target.value) if field.buttons else target.value)
                    self.get_list(locals_).append(field)
                case "READ_GETS":
                    if self.format_procedure is not None:
                        self.eval(self.format_procedure)
                    fields = self.get_list(locals_)
                    save = bool(operands and operands[0])
                    if self.library_profile in DIO_PROFILES and "READMODAL" in self.routines:
                        self.invoke("READMODAL", [fields])
                        if not save:
                            fields.clear()
                    else:
                        self.read_get_fields(fields, save=save)
                case "JUMP_FALSE" | "JUMP_TRUE":
                    value = stack.pop()
                    if type(value) is not bool:
                        self.signal_error("conditional", 1066, [value], substitute=False)
                    if value == (opcode == "JUMP_TRUE"):
                        pc = operands[0]
                case "DUP":
                    stack.append(stack[-1])
                case "ASSIGN_REFERENCE":
                    target = stack.pop()
                    value = stack.pop()
                    stack.append(target.assign(value))
                case "POP":
                    stack.pop()
                case "RETURN_LAST":
                    return last_call.value if last_call is not None else None
                case "RETURN":
                    return stack.pop()
                case _:
                    raise RuntimeFault(f"Unknown opcode: {opcode}")
        if limit is None:
            raise RuntimeFault("Bytecode ended without RETURN")

    def version(self):
        return "Clipper (R) 5.3 Intl."

    def exe_name(self):
        return str(self.program_path.resolve().with_suffix(".EXE")).replace("/", "\\")

    def memo_read(self, name=None):
        if isinstance(name, str) and name:
            for path in self.work_areas.paths.candidates(name, ""):
                try:
                    return path.read_bytes().partition(b"\x1a")[0].decode("cp437")
                except OSError:
                    continue
        return ""

    def memo_write(self, name, content):
        try:
            atomic_write(self.work_areas.paths.location(name, ""), content.encode("cp437") + b"\x1a")
        except OSError:
            return False
        return True

    def set_cancel(self, value=None):
        previous = self.cancel_enabled
        if type(value) is bool:
            self.cancel_enabled = value
        return previous

    def seconds(self):
        now = self.dos_clock.now()
        return now.hour * 3600 + now.minute * 60 + now.second + Decimal(now.microsecond) / 1000000

    def tools_file_operation(self, rename, name=None, destination=None):
        if not isinstance(name, str) or (rename and not isinstance(destination, str)):
            code = 2
        elif rename:
            code = rename_file(name, destination)
        else:
            code = erase_file(name)
            if code:
                # The CT delete routine asks DOS for its last extended error.
                code = self.tools_settings.last_error or code
        self.tools_settings.record_error(code)
        return -code

    def set_tools_share(self, value=None):
        mode = int(value) if type(value) in NUMERIC_TYPES else 0
        if 0 <= mode <= 15:
            self.tools_share = mode
            return True
        return False

    def set_errorlevel(self, value=None):
        previous = self.errorlevel
        if value is not None:
            self.errorlevel = value & 255
        return previous

    def net_error(self, value=None):
        previous = self.network_error
        if isinstance(value, bool):
            self.network_error = value
        return previous

    def error_block(self, handler=None):
        previous = self.error_handler
        if isinstance(handler, Block):
            self.error_handler = handler
        return previous

    def break_sequence(self, value=None):
        raise SequenceBreak(value)

    def quit(self):
        raise ProgramQuit()

    def clear_all(self):
        self.work_areas.close_all()
        self.set_output_file(19, "")
        self.set_output_file(22, "")
        self.alternate_output = self.extra_output = False
        self.format_procedure = None
        self.clear_memory()

    def set_format(self, procedure):
        self.format_procedure = procedure

    def input_box(self, *args):
        if len(args) == 5 and isinstance(args[2], str) and type(args[3]) in NUMERIC_TYPES:
            title, message, initial, width, picture = args
            args = initial, picture, width, message, title
        return input_box(self.terminal, Cell, *args)

    def fread(self, handle, buffer, count):
        if not isinstance(buffer, Cell) or not isinstance(buffer.value, str) or not 0 <= count <= len(buffer.value):
            return 0
        data = self.files.read(handle, count)
        buffer.value = data.decode("cp437") + buffer.value[len(data):]
        return len(data)

    def str(self, number, width=None, decimals=None):
        return number_text(require_number(number), width, decimals)

    def alltrim(self, *args):
        if args and isinstance(args[0], str):
            return args[0].strip(" ")
        self.signal_error("ALLTRIM", 2022, list(args) if args else None)
        return None

    def ltrim(self, value):
        return value.lstrip(" ")

    def rtrim(self, value):
        return value.rstrip(" ")

    def strzero(self, number, width=None, decimals=None):
        return number_text(require_number(number), width, decimals, pad="0")

    def set_option(self, option, value=None, append=False):
        if type(option) not in NUMERIC_TYPES:
            return None
        option = int(option)
        if option == 16:
            return self.terminal.set_cursor_style(value)
        if option in (17, 18, 21):
            name = {17: "console_output", 18: "alternate_output", 21: "extra_output"}[option]
            previous = getattr(self, name)
            if isinstance(value, str) and value.upper() in ("ON", "OFF"):
                value = value.upper() == "ON"
            if type(value) is bool:
                setattr(self, name, value)
            return previous
        if option == 23:
            previous = self.printer_output
            if isinstance(value, str) and value.upper() in ("ON", "OFF"):
                value = value.upper() == "ON"
            if type(value) is bool:
                self.printer_output = value
            return previous
        if option == 25:
            previous = self.printer.margin
            if type(value) in NUMERIC_TYPES:
                self.printer.margin = max(0, int(value))
            return previous
        if option == 34:
            previous = self.form.delimiter_chars
            if isinstance(value, str):
                self.form.delimiter_chars = value[:2].ljust(2)
            return previous
        if option == 36:
            previous = self.form.message_row
            if type(value) in NUMERIC_TYPES:
                self.form.message_row = max(0, int(value))
            return previous
        if option == 39:
            previous = self.event_mask
            if type(value) in NUMERIC_TYPES:
                self.event_mask = int(value) & 159
            return previous
        if option == 40:
            return self.video_mode(value)
        if option == 42:
            return self.work_areas.set_memo_extension(value)
        if option in (19, 22):
            return self.set_output_file(option, value, append)
        if option == 20:
            return self.printer.select(value)
        if option == 24:
            return self.printer.target(value, append)
        if option == 14:
            return self.terminal.set_typeahead(int(value) if type(value) in NUMERIC_TYPES else None)
        if option in (6, 7):
            return self.work_areas.paths.set(option, value)
        if option in (3, 4, 5):
            previous, setter = {
                3: (self.decimal_places, self.set_decimals),
                4: (self.dates.format, self.dates.set_format),
                5: (self.dates.epoch, self.dates.set_epoch),
            }[option]
            if option == 4 and isinstance(value, str):
                setter(value)
            elif option != 4 and type(value) in NUMERIC_TYPES:
                setter(int(value))
            return previous
        areas = self.work_areas
        logical = {
            1: (self.exact, lambda flag: setattr(self, "exact", flag)),
            2: (self.fixed, lambda flag: setattr(self, "fixed", flag)),
            8: (bool(areas.exclusive), areas.set_exclusive),
            9: (areas.softseek, lambda flag: setattr(areas, "softseek", flag)),
            10: (areas.unique, areas.set_unique),
            11: (areas.hide_deleted, areas.set_deleted),
            26: (self.form.bell, lambda flag: setattr(self.form, "bell", flag)),
            27: (self.form.confirm, lambda flag: setattr(self.form, "confirm", flag)),
            28: (self.form.escape, lambda flag: setattr(self.form, "escape", flag)),
            29: (self.form.insert, lambda flag: setattr(self.form, "insert", flag)),
            30: (self.form.exit_at_ends, lambda flag: setattr(self.form, "exit_at_ends", flag)),
            31: (self.form.intensity, lambda flag: setattr(self.form, "intensity", flag)),
            32: (self.form.scoreboard, lambda flag: setattr(self.form, "scoreboard", flag)),
            33: (self.form.delimiters, lambda flag: setattr(self.form, "delimiters", flag)),
            35: (self.form.wrap_menu, lambda flag: setattr(self.form, "wrap_menu", flag)),
            37: (self.form.message_center, lambda flag: setattr(self.form, "message_center", flag)),
            44: (self.optimize, lambda flag: setattr(self, "optimize", flag)),
        }
        if option not in logical:
            return None
        previous, setter = logical[option]
        if type(value) is bool:
            setter(value)
        elif isinstance(value, str):
            setter(value.upper().startswith("ON"))
        return previous

    def tools_logical_option(self, option, value=None):
        return self.set_option(option, value if type(value) is bool else None)

    def tools_century(self, value=None):
        previous = self.dates.century
        if type(value) is bool:
            self.dates.set_century(value)
        elif isinstance(value, str):
            self.dates.set_century(value.upper().startswith("ON"))
        return previous

    def tools_date_format(self):
        formats = {
            "mm/dd": 1, "yy.mm": 2, "dd/mm": 3, "dd.mm": 5,
            "dd-mm": 6, "yy/mm": 7, "mm-dd": 8,
        }
        source = self.dates.format.lower()
        groups = []
        previous = ""
        for char in source:
            if char not in "dmy" or char != previous:
                groups.append(char * 2 if char in "dmy" else char)
            previous = char
        return formats.get("".join(groups)[:5], 1)

    def tools_all(self, value=None):
        if isinstance(value, str) and len(value.split("\0", 1)[0]) != len(self.tools_profile):
            return ""
        flags = list(self.tools_profile)
        selectors = {2: self.tools_settings.carry, 3: self.dates.century,
                     6: self.tools_cursor_switch(), 9: device_switch(self)}
        selectors.update((index, self.set_option(option)) for index, option in TOOLS_PROFILE_OPTIONS.items())
        for index, enabled in selectors.items():
            flags[index] = "1" if enabled else "0"
        previous = "".join(flags)

        if isinstance(value, str):
            self.tools_profile = value[:len(flags)]
            self.tools_settings.carry = value[2] == "1"
            self.dates.set_century(value[3] == "1")
            if selectors[6] != (value[6] == "1"):
                self.tools_cursor_switch(value[6] == "1")
            device_switch(self, value[9] == "1")
            for index, option in TOOLS_PROFILE_OPTIONS.items():
                self.set_option(option, value[index] == "1")
        return previous

    def set_decimals(self, places):
        self.decimal_places = max(0, int(places))

    def space(self, length):
        return " " * length

    def len(self, value):
        if isinstance(value, (str, list, SuperObject)):
            return len(value)
        return self.signal_error("LEN", 1111, [value])

    def abs(self, value):
        if type(value) in NUMERIC_TYPES:
            return abs(value)
        return self.signal_error("ABS", 1089, [value])

    def substr(self, value, start, length=None):
        start = int(require_number(start))
        offset = start - 1 if start > 0 else max(0, len(value) + start)
        return value[offset:] if length is None else value[offset:offset + max(0, int(require_number(length)))]

    def at(self, *args):
        search, target = (args + (None, None))[:2]
        if not isinstance(search, str) or not isinstance(target, str):
            return self.signal_error("AT", 1108, list(args))
        return target.find(search) + 1

    def strtran(self, *args):
        source, search, replacement, start, count = (args + (None,) * 5)[:5]
        if not isinstance(source, str) or not isinstance(search, str):
            self.signal_error("STRTRAN", 1126, list(args))
            return None
        start = int(start) if type(start) in NUMERIC_TYPES else 1
        count = int(count) if type(count) in NUMERIC_TYPES else -1
        if not search or start == 0 or count == 0:
            return None
        if start < 0:
            return source
        replacement = replacement if isinstance(replacement, str) else ""
        offset = 0
        for _ in range(start - 1):
            match = source.find(search, offset)
            if match == -1:
                return source
            offset = match + len(search)
        return source[:offset] + source[offset:].replace(search, replacement, -1 if count < 0 else min(count, len(source)))

    def savescreen(self, top, left, bottom, right):
        return self.terminal.capture_screen(top, left, bottom, right)

    def save_full_screen(self, to_variable=False):
        screen = self.terminal
        snapshot = self.savescreen(0, 0, screen.row_count - 1, screen.column_count - 1)
        if to_variable:
            return snapshot
        self.screen_buffer = snapshot

    def restore_full_screen(self, snapshot=None):
        screen = self.terminal
        snapshot = self.screen_buffer if snapshot is None else snapshot
        if snapshot is not None:
            screen.restore_screen(0, 0, screen.row_count - 1, screen.column_count - 1, snapshot)

    def row(self):
        return self.terminal.row

    def col(self):
        return self.terminal.col

    def maxrow(self, physical=False):
        rows = self.terminal.physical_mode[0] if physical is True else self.terminal.row_count
        return rows - 1

    def maxcol(self, physical=False):
        cols = self.terminal.physical_mode[1] if physical is True else self.terminal.column_count
        return cols - 1

    def setmode(self, rows, columns):
        return self.terminal.set_mode(rows, columns)

    def video_mode(self, mode=None):
        screen = self.terminal
        previous = BIOS_MODE if screen.graphics is not None else 3
        if mode == 3:
            screen.set_graphics(None)
        elif mode == BIOS_MODE:
            if self.video_surface is None:
                self.video_surface = GraphicsScreen(mouse_enabled=True, show_text=True)
            screen.set_graphics(self.video_surface)
        elif mode is not None:
            raise RuntimeFault("SET VIDEOMODE supports text mode 3 and graphics mode 18")
        return previous

    def center(self, text, width=None, fill=" ", both=False):
        if type(width) is not int:
            args = (width, fill, both)
            width = self.terminal.column_count - 2 * self.terminal.col
            fill = next((arg for arg in args if isinstance(arg, str)), " ")
            both = any(arg is True for arg in args)
        elif type(fill) is bool:
            both, fill = fill, " "
        char = char_arg(fill)
        text = text.rstrip(char)[:max(0, width)]
        spare = max(0, width - len(text))
        return char * (spare // 2) + text + (char * ((spare + 1) // 2) if both else "")

    def valtype(self, value):
        if type(value) in NUMERIC_TYPES:
            return "N"
        return {str: "C", MemoText: "M", bool: "L", type(None): "U", list: "A", Block: "B", SuperBlock: "B", ClipperDate: "D"}.get(type(value), "O")

    def type_of_expression(self, expression):
        try:
            return self.valtype(self.evaluate_macro(expression))
        except (RuntimeFault, ValueError, TypeError):
            return "U"

    def array_equal(self, left, right):
        if isinstance(left, list) or isinstance(right, list):
            return left is right
        return binary("COMPARE", left, right, self.exact)

    def memory(self, mode=1):
        if mode != 1:
            raise RuntimeFault("MEMORY supports the Clipper working-block estimate (mode 1)")
        return 64

    def qout(self, *values):
        if self.console_output:
            if self.keys.no_line:
                self.keys.no_line = False
                self.terminal.cursor(self.terminal.row, 0)
            else:
                self.terminal.next_line()
        if self.alternate_output and self.alternate_file is not None:
            self.alternate_file.write(b"\r\n")
        if self.extra_output and self.extra_file is not None:
            self.extra_file.write(b"\r\n")
        if self.printer_output:
            self.printer.console_line()
        self.qqout(*values)

    def qqout(self, *values):
        text = " ".join(self.display_value(value) for value in values)
        self.console_text(text)

    def console_text(self, text, to_printer=False, target=None):
        if self.console_output:
            self.terminal.output(text)
        if self.alternate_output and self.alternate_file is not None:
            self.alternate_file.write(text.encode("cp437"))
        if self.extra_output and self.extra_file is not None:
            self.extra_file.write(text.encode("cp437"))
        if self.printer_output or to_printer:
            self.printer.console_text(text)
        if target is not None:
            path = self.work_areas.paths.location(target, ".TXT")
            atomic_write(path, text.encode("cp437") + b"\x1a")

    def text_output(self, text, to_printer, target):
        def substitute(match):
            cell = self.find_memvar(match[1].upper())
            return cell.value if cell is not None and isinstance(cell.value, str) else match[0]

        text = re.sub(r"&([A-Za-z_][A-Za-z_0-9]*)\.?", substitute, text)
        self.console_text(text, to_printer, target)

    def type_file(self, name, to_printer=False, target=None):
        path = self.work_areas.paths.location(name, ".TXT", search=True)
        data = path.read_bytes()
        self.console_text(data.partition(b"\x1a")[0].decode("cp437"), to_printer)
        if target is not None:
            atomic_write(self.work_areas.paths.location(target, ".TXT"), data)

    def list_directory(self, files=None):
        specification = files or "*.DBF"
        paths = self.work_areas.paths
        pattern = str(paths.native(paths.default) / specification) if not any(char in specification for char in "/\\:") else specification
        for name, size, date, time, _ in self.file_search.directory(pattern):
            if files is None:
                path = paths.location(name, ".DBF")
                with path.open("rb") as stream:
                    header = stream.read(8)
                if len(header) != 8 or header[0] not in (0x03, 0x83, 0xF5):
                    continue
                size = int.from_bytes(header[4:], "little")
            self.qout(f"{name:12} {size:10d} {self.dates.render(date)} {time}")

    def run_host_command(self, command):
        if not isinstance(command, str) or not command.strip():
            raise RuntimeFault("RUN requires a nonempty character command")
        process = subprocess.run(command, shell=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, errors="replace", check=False)
        if process.stdout:
            text = process.stdout.encode("cp437", "replace").decode("cp437")
            self.console_text(text.replace("\n", "\r\n"))
        return process.returncode

    def memo_edit(self, *args):
        with self.keys.input_mode(5):
            return memoedit(self.form, self.invoke, *args)

    def accept_line(self, prompt=None, *, mode=2):
        if self.inspection_steps is not None:
            raise RuntimeFault("Class(y) inspector methods cannot read keyboard input")
        if prompt is not None:
            self.qout(prompt)
        line = []
        screen = self.terminal
        with self.keys.input_mode(mode):
            for key, code in screen.events():
                if key == "enter":
                    break
                if key == "backspace" and line:
                    character, row, col = line.pop()
                    if self.console_output:
                        screen.write(row, col, " ")
                        screen.cursor(row, col)
                elif 32 <= code <= 255 and len(line) < 255:
                    character = bytes((code,)).decode("cp437")
                    line.append((character, screen.row, screen.col))
                    if self.console_output:
                        screen.output(character)
        return "".join(character for character, _, _ in line)

    def set_output_file(self, option, name=None, append=False):
        extra = option == 22
        stream = self.extra_file if extra else self.alternate_file
        previous = self.extra_filename if extra else (stream.name if stream is not None else "")
        if not isinstance(name, str):
            return previous
        if stream is not None:
            stream.write(b"\x1a")
            stream.close()
        if extra:
            self.extra_file, self.extra_filename = None, ""
        else:
            self.alternate_file = None
        if name.strip():
            suffix = ".PRN" if extra else ".TXT"
            path = self.work_areas.paths.location(name, suffix)
            stream = path.open("r+b" if append and path.exists() else "w+b")
            if extra:
                self.extra_file = stream
                self.extra_filename = name if PureWindowsPath(name).suffix else name + suffix
            else:
                self.alternate_file = stream
            if append and stream.seek(0, 2):
                stream.seek(-1, 2)
                if stream.read(1) == b"\x1a":
                    stream.seek(-1, 2)
        return previous

    def display_value(self, value):
        kind = type(value)
        if kind in (str, MemoText):
            return value
        if kind is bool:
            return ".T." if value else ".F."
        if kind in NUMERIC_TYPES:
            if self.fixed:
                return number_text(value, places=self.decimal_places)
            return self.str(value)
        if kind is ClipperDate:
            return self.dates.render(value)
        if value is None:
            return "NIL"
        raise RuntimeFault(f"Unsupported output type: {self.valtype(value)}")

    def transform(self, value, picture):
        if isinstance(picture, str):
            flags, _, template = picture.partition(" ")
            if isinstance(value, str) and flags == "@!":
                value = value.upper()
                picture = template.strip()
                if not picture:
                    return value
            if type(value) is bool:
                marker = (template.lstrip() if flags.startswith("@") else picture)[:1]
                if marker.upper() == "Y":
                    return "Y" if value else "N"
                if not marker or marker.upper() == "L":
                    return "T" if value else "F"
                return marker
            if isinstance(value, ClipperDate) and set(picture) <= set("9.,/- "):
                return self.dates.render(value)
            if type(value) in NUMERIC_TYPES:
                return picture_number(value, picture)
            if isinstance(value, str) and picture and set(picture.upper()) <= {"X", "9"}:
                return value[:len(picture)]
        raise RuntimeFault(f"Unsupported TRANSFORM picture for type {self.valtype(value)}")

    def copy_file(self, source, target):
        paths = self.work_areas.paths
        source = paths.location(source, "", search=True)
        target = paths.location(target, "")
        if source == target or (target.exists() and source.samefile(target)):
            raise RuntimeFault("COPY FILE requires different source and destination files")
        atomic_write(target, source.read_bytes())

    def empty(self, value):
        if isinstance(value, str):
            return not value.strip(" \t\r\n")
        if isinstance(value, ClipperDate):
            return value.julian == 0
        if type(value) in (list, bool, *NUMERIC_TYPES) or value is None:
            return not value
        return False

    def case_text(self, value, upper):
        transform = str.upper if upper else str.lower
        result = []
        for char in value:
            changed = transform(char)
            if len(changed) == 1:
                try:
                    changed.encode("cp437")
                    char = changed
                except UnicodeEncodeError:
                    pass
            result.append(char)
        return "".join(result)

    def csetref(self, value=None):
        previous = self.suppress_tool_return
        if type(value) is bool:
            self.suppress_tool_return = value
        return previous

    def numcount(self, count=None, reset=False):
        if count is not None:
            self.tools_count = int(count) if reset else self.tools_count + int(count)
        return self.tools_count

    def set_key(self, code=None, *new_binding):
        if type(code) not in NUMERIC_TYPES or not -32768 <= int(code) <= 32767:
            return None
        code = int(code)
        previous = self.key_bindings.get(code)
        if new_binding:
            binding = new_binding[0]
            if isinstance(binding, Block):
                self.key_bindings[code] = binding
            elif binding is None:
                self.key_bindings.pop(code, None)
        return previous

    def tools_key_name(self, key=None, name=None):
        if type(key) not in NUMERIC_TYPES or not -47 <= int(key) <= 464:
            return ""
        key = int(key)
        if not isinstance(name, str):
            return self.tools_key_names.get(key, "")
        if name.upper() in self.routines:
            self.tools_key_names[key] = name.upper()
        else:
            self.tools_key_names.pop(key, None)
        return None

    def save_named_keys(self):
        names = bytearray(2024)
        for key, name in self.tools_key_names.items():
            pos = (key + 47) * 4
            if pos + 4 <= len(names):
                names[pos:pos + 4] = (1 + self.tools_key_symbols.index(name)).to_bytes(4, "little")
        return [*self.save_set_key(), names.decode("cp437")]

    def restore_named_keys(self, snapshot=None):
        if (not isinstance(snapshot, list) or not snapshot or not isinstance(snapshot[-1], str)
                or len(snapshot[-1]) != 2024):
            return False
        ids = snapshot[-1].encode("cp437")
        names = {}
        for pos in range(0, len(ids), 4):
            symbol = int.from_bytes(ids[pos:pos + 4], "little")
            if symbol > len(self.tools_key_symbols):
                return False
            if symbol:
                names[pos // 4 - 47] = self.tools_key_symbols[symbol - 1]
        if not self.restore_set_key(snapshot[:-1]):
            return False
        self.tools_key_names = names
        return True

    def save_set_key(self):
        keys = b"".join(code.to_bytes(2, "little", signed=True) for code in self.key_bindings)
        return [keys.decode("cp437"), *self.key_bindings.values()]

    def restore_set_key(self, snapshot=None):
        if (not isinstance(snapshot, list) or not snapshot or not isinstance(snapshot[0], str)
                or len(snapshot[0]) != 2 * (len(snapshot) - 1)
                or not all(isinstance(block, Block) for block in snapshot[1:])):
            return False
        packed = snapshot[0].encode("cp437")
        codes = [int.from_bytes(packed[offset:offset + 2], "little", signed=True)
                 for offset in range(0, len(packed), 2)]
        self.key_bindings.clear()
        self.key_bindings.update(zip(codes, snapshot[1:]))
        return True

    def tools_get_list(self):
        if self.form.active_fields is not None:
            return self.form.active_fields
        cell = self.find_memvar("GETLIST")
        fields = cell.value if cell is not None else self.form.gets
        return fields if isinstance(fields, list) else []

    def tools_get_field(self, position, field, default):
        fields = self.tools_get_list()
        position = self.form.active_index if position is None else position
        if type(position) not in NUMERIC_TYPES or not 1 <= int(position) <= len(fields):
            return default
        return getattr(fields[int(position) - 1], field, default)

    def save_gets(self):
        cell = self.find_memvar("GETLIST")
        previous = cell.value if cell is not None else self.form.gets
        self.restore_gets([])
        return previous

    def restore_gets(self, snapshot=None):
        if not isinstance(snapshot, list):
            return False
        cell = self.find_memvar("GETLIST")
        if cell is not None:
            cell.value = snapshot
        else:
            self.form.gets = snapshot
        return True

    def save_cursor(self):
        terminal = self.terminal
        return (terminal.cursor_style << 16) | ((terminal.row & 255) << 8) | (terminal.col & 255)

    def restore_cursor(self, state=None):
        state = int(state) if type(state) in NUMERIC_TYPES else 0
        self.terminal.set_cursor_style((state >> 16) & 255)
        self.terminal.cursor((state >> 8) & 255, state & 255)
        return ""

    def get_tool_input(self, initial=None, row=None, col=None, say=False, prompt=None, *, secret=False):
        if not isinstance(initial, str) or not initial:
            return ""
        row = int(row) if type(row) in NUMERIC_TYPES else self.terminal.row
        col = int(col) if type(col) in NUMERIC_TYPES else self.terminal.col
        prompt = prompt + " " if isinstance(prompt, str) and prompt else ""
        with self.keys.input_mode(10 if secret else 9):
            return self.form.read_text(Cell(initial), row, col, say is True, prompt, secret=secret)

    def inkey(self, timeout=None, mask=None):
        if self.inspection_steps is not None:
            raise RuntimeFault("Class(y) inspector methods cannot read keyboard input")
        self.input_started = True
        mask = self.event_mask if mask is None else int(mask)
        deadline = monotonic() + abs(float(timeout)) if timeout else None
        caller, line, previous_line = self.input_site
        self.keys.before_input(caller, previous_line)
        while True:
            self.keys.timers(caller if timeout is not None else "", line if timeout is not None else 0)
            polling = (timeout is None or deadline is not None or self.keys.interval or self.keys.alarm
                       or self.keys.bios or self.terminal.injected_keys)
            event = self.terminal.poll_event() if polling else next(self.terminal.events(), None)
            if event is None:
                if timeout is None or (deadline is not None and monotonic() >= deadline):
                    return 0
                if polling:
                    sleep(0.005)
                    continue
                raise RuntimeFault("INKEY reached the end of the keyboard input")
            key, code = event
            if isinstance(key, GraphicsPointer):
                if self.basecls_mouse is not None:
                    mouse_record_pointer(self, key)
                code = self.pointer_key_code(key, mask)
                self.mouse_pointer = key
                if code:
                    return code
            elif mask & 128:
                return code

    def pointer_key_code(self, pointer, mask):
        previous = self.mouse_pointer or GraphicsPointer(pointer.x, pointer.y, 0)
        for button, down, up in ((1, 2, 4), (2, 8, 16)):
            if (pointer.buttons ^ previous.buttons) & button:
                changed = down if pointer.buttons & button else up
                if mask & changed:
                    return 1001 + changed.bit_length() - 1
        if mask & 1 and (previous.x, previous.y) != (pointer.x, pointer.y):
            return 1001
        return 0

    def next_key(self, *_):
        event = self.terminal.peek_event()
        if event is None:
            return 0
        key, code = event
        return self.pointer_key_code(key, self.event_mask) if isinstance(key, GraphicsPointer) else code

    def inkey_trap(self, timeout=None):
        saved_site, self.input_site = self.input_site, ("INKEYTRAP", 0, 0)
        regular_input = self.input_started
        try:
            if not self.input_started:
                self.terminal.injected_keys.clear()
            while True:
                code = self.inkey(timeout)
                if not code or code not in self.key_bindings:
                    return code
                caller, line, _ = saved_site
                self.eval(self.key_bindings[code], caller, line, "")
        finally:
            self.input_site = saved_site
            self.input_started = regular_input

    def keyboard_switch(self, enabled):
        if type(enabled) is bool:
            self.keys.disabled = not enabled
        return ""

    def scan_key(self, extended=None):
        if self.keys.bios:
            return self.keys.bios.popleft()
        for key in self.terminal.physical_keys():
            if isinstance(key, GraphicsPointer) or key == "ignored":
                continue
            code = KEY_CODES.get(key, 0)
            if len(key) == 1 and (byte := key.encode("cp437", errors="ignore")):
                code = byte[0]
            return self.terminal.scan_code(key, code)
        raise RuntimeFault("SCANKEY reached the end of the keyboard input")

    def set_function_key(self, number, text):
        if type(number) not in NUMERIC_TYPES or not 1 <= int(number) <= 40 or not isinstance(text, str):
            raise RuntimeFault("SET FUNCTION requires a number from 1 to 40 and character text")
        number = int(number)
        code = KEY_CODES[f"f{number}"] if number <= 10 else 1 - number
        binding = Block([], [["CONST", text], ["CALL", "_PLYPPER_KEYBOARD", 1], ["RETURN"]], {}) if text else None
        self.set_key(code, binding)

    def wait_for_key(self, prompt="Press any key to continue...", *, binding_site=None):
        self.qout(prompt)
        with self.keys.input_mode(1):
            while True:
                code = self.inkey(0)
                binding = self.key_bindings.get(code)
                if binding is None:
                    break
                caller, line = binding_site or (self.current_routine, self.input_site[1])
                self.eval(binding, caller, line, "")
        if 32 <= code <= 255:
            key = bytes((code,)).decode("cp437")
            self.qqout(key)
            return key
        return "\0"

    def tools_cursor_switch(self, enabled=None):
        previous = bool(self.terminal.cursor_style)
        if type(enabled) is bool:
            self.terminal.set_cursor_style(int(enabled))
        return previous

    def tools_set_last_key(self, code=None):
        self.terminal.last_key = int(code) if type(code) in NUMERIC_TYPES else 0
        return ""

    def tools_millisec(self, milliseconds=None):
        if type(milliseconds) in NUMERIC_TYPES and 1 <= milliseconds <= 65535:
            self.terminal.pause(int(milliseconds))
            self.keys.timers("MILLISEC")
        return ""

    def tools_wait_period(self, delay=None):
        now = monotonic()
        if type(delay) in NUMERIC_TYPES:
            self.wait_period_deadline = now + int(delay) / 100
        return now < self.wait_period_deadline

    def last_key(self):
        return self.terminal.last_key

    def updated(self):
        return self.form.updated

    def chr(self, number):
        if type(number) not in NUMERIC_TYPES:
            return self.signal_error("CHR", 1104, [number])
        return bytes((int(number) & 255,)).decode("cp437")

    def asc(self, value):
        return value[0].encode("cp437")[0] if value else 0

    def tbrowse_db(self, top, left, bottom, right):
        area = self.work_areas.current
        number = self.work_areas.selected
        area.area()
        return CallbackBrowse(area, self.terminal, lambda block, *args: self.eval_in_area(number, block, *args),
                              top, left, bottom, right, self.dates.render, database_navigation=True)

    def dbedit(self, *args):
        area = self.work_areas.current
        if area.table is None:
            return self.invoke("DBGOBOTTOM", [])
        return dbedit(area, self.terminal, self.evaluate_macro, self.dates, self.invoke, *args)

    def eval_in_area(self, number, block, *args):
        current = self.work_areas.selected
        self.work_areas.selected = number
        try:
            return self.eval(block, *args)
        finally:
            self.work_areas.selected = current

    def area_action(self, block):
        if block is None:
            return None
        if not isinstance(block, Block):
            raise RuntimeFault("A database operation requires a codeblock")
        number = self.work_areas.selected
        return lambda: self.eval_in_area(number, block)

    def area_condition(self, block):
        if block is None:
            return None
        action = self.area_action(block)
        return lambda: require_logical(action())

    def dbsetfilter(self, block, text=""):
        self.work_areas.current.set_filter(self.area_condition(block), text)

    def locate(self, block=None, stop=None, count=None, record=None, rest=False):
        self.work_areas.current.locate(self.area_condition(block), self.area_condition(stop), count, record, rest)

    def dbsetrelation(self, child, block, text="", additive=True):
        if block is None:
            raise RuntimeFault("A DBF relation requires a codeblock")
        self.work_areas.set_relation(child, self.area_action(block), text, additive=additive)

    def order_set_relation(self, child, block, text="", additive=True):
        if block is None:
            raise RuntimeFault("A DBF relation requires a codeblock")
        number = self.work_areas.area_number(child)
        scope = (block, lambda: self.eval_in_area(number, block))
        self.work_areas.set_relation(number, self.area_action(block), text, additive=additive, scope=scope)

    def db_eval(self, block, where=None, stop=None, count=None, record=None, rest=False):
        if block is None:
            raise RuntimeFault("DBEVAL requires an action codeblock")
        self.work_areas.current.evaluate_records(
            self.area_action(block), self.area_condition(where), self.area_condition(stop), count, record, rest,
        )

    def db_sort(self, name, fields, where=None, stop=None, count=None, record=None, rest=False):
        columns = [(field, "") if isinstance(field, str) else field for field in fields]
        self.work_areas.sort_to(name, columns, self.area_condition(where), self.area_condition(stop), count, record, rest)

    def db_total(self, name, key, fields, where, stop, count, record, rest):
        self.work_areas.total_to(name, self.area_action(key), fields, self.area_condition(where),
                                 self.area_condition(stop), count, record, rest)

    def db_join(self, alias, name, fields, condition):
        self.work_areas.join_to(alias, name, fields, self.area_condition(condition))

    def db_update(self, alias, key, random, action):
        areas = self.work_areas
        source_number = areas.area_number(alias)
        source, target = areas.areas[source_number], areas.current
        target.writable_table()
        if source is target or (target.shared and (target.locks.file_lease is None or target.locks.record_leases)):
            raise ValueError("UPDATE requires a separate source work area and a locked destination table")
        target_key = self.area_action(key)
        update = self.area_action(action)
        records = {}
        if not random:
            def remember_record():
                value = target_key()
                records.setdefault((type(value) is bool, value), target.recno())

            target.evaluate_records(remember_record)

        def copy_fields():
            value = self.eval_in_area(source_number, key)
            if random:
                if not target.seek(value, soft=False):
                    return
            else:
                recno = records.get((type(value) is bool, value))
                if recno is None:
                    return
                target.go_to(recno)
            update()

        source.evaluate_records(copy_fields)

    def db_list(self, expressions, off, to_printer, target, where, stop, count, record, rest):
        area = self.work_areas.current
        if not expressions:
            expressions = [Block([], [["GET_FIELD", None, field.name], ["RETURN"]], {}) for field in area.area().fields]
        output = [] if target is not None else None

        def display_record():
            prefix = "" if off else f"{area.recno():7d} "
            text = "\r\n" + prefix + " " + "".join(self.list_value(expression) + " " for expression in expressions)
            self.console_text(text, to_printer)
            if output is not None:
                output.append(text)

        area.evaluate_records(display_record, self.area_condition(where), self.area_condition(stop), count, record, rest)
        if output is not None:
            path = self.work_areas.paths.location(target, ".TXT")
            atomic_write(path, "".join(output).encode("cp437") + b"\x1a")

    def list_value(self, expression):
        value = self.eval(expression)
        opcode, *arguments = expression.code[0]
        if type(value) in NUMERIC_TYPES and len(expression.code) == 2 and opcode in ("GET_NAME", "GET_FIELD"):
            alias, name = (None, arguments[0]) if opcode == "GET_NAME" else arguments
            area = self.work_areas.field_area(alias)
            if area.table is not None and (number := area.field_pos(name)):
                field = area.table.field(number)
                return self.str(value, field.length, field.decimals)
        return self.display_value(value)

    def print_form(self, kind, name, printer, target, heading, flags, where, stop, count, record, rest):
        path = self.work_areas.paths.location(name, ".LBL" if kind == "LABEL" else ".FRM", search=True)
        scope = (self.area_condition(where), self.area_condition(stop), count, record, rest)
        if kind == "LABEL":
            layout = LabelLayout.load(path.read_bytes())
            content = self.label_lines(layout, scope, "SAMPLE" in flags)
            text = "".join(line + "\r\n" for line in content)
        else:
            layout = ReportLayout.load(path.read_bytes())
            content = self.report_lines(layout, scope, heading, flags, printer)
            text = "\r\n" + "".join(line + "\r\n" for line in content)
        previous = self.console_output
        try:
            if "NOCONSOLE" in flags:
                self.console_output = False
            self.console_text(text, printer, target)
        finally:
            self.console_output = previous

    def label_lines(self, layout, scope, sample):
        expressions = [Block([], compile_macro(expression), {}) for expression in layout.expressions if expression]
        lines, labels = [], []
        if sample:
            examples = [["*" * layout.width] * layout.height] * layout.across
            while True:
                lines.extend(layout.band(examples, full=True))
                self.terminal.output("Do you want more samples? (Y/N)")
                if self.inkey(0) in (ord("N"), ord("n"), 27):
                    break

        def append_label():
            label = []
            for expression in expressions:
                value = self.display_value(self.eval(expression)).rstrip()
                if value:
                    label.append(value[:layout.width])
            labels.append(label + [""] * (layout.height - len(label)))
            if len(labels) == layout.across:
                lines.extend(layout.band(labels, full=True))
                labels.clear()

        self.work_areas.current.evaluate_records(append_label, *scope)
        if labels:
            lines.extend(layout.band(labels, full=False))
        return lines

    def report_lines(self, layout, scope, heading, flags, printer):
        expressions = [Block([], compile_macro(column.expression), {}) for column in layout.columns]
        groups = [Block([], compile_macro(expression), {}) for expression, _ in layout.groups]
        plain, summary = bool(layout.options & 4) or "PLAIN" in flags, layout.summary or "SUMMARY" in flags
        date = self.dates.render(self.dos_clock.date())
        page = 1
        lines = layout.header(page, date, heading, plain)
        page_start = 0
        group_values = None
        totals = [0 if column.total else "" for column in layout.columns]
        subtotals = [totals.copy() for _ in groups]

        def emit(row):
            nonlocal page, page_start
            if len(lines) - page_start >= layout.page_lines and not plain:
                page += 1
                page_start = len(lines)
                lines.extend(layout.header(page, date, heading, plain))
            lines.append(row)

        def record_row():
            nonlocal group_values
            current_groups = [self.eval(block) for block in groups]
            if current_groups != group_values:
                first = 0 if group_values is None else next(i for i, (new, old) in enumerate(zip(current_groups, group_values)) if new != old)
                for i in reversed(range(first, len(groups))):
                    if group_values is not None and any(column.total for column in layout.columns):
                        emit(" " * layout.left + "** Subtotal **")
                        for row in layout.row(subtotals[i], self.display_value):
                            emit(row)
                    subtotals[i] = [0 if column.total else "" for column in layout.columns]
                for i in range(first, len(groups)):
                    emit(" " * layout.left + layout.groups[i][1] + " " + self.display_value(current_groups[i]).strip())
                group_values = current_groups
            values = [self.eval(block) for block in expressions]
            for index, (column, value) in enumerate(zip(layout.columns, values)):
                if column.total and type(value) in NUMERIC_TYPES:
                    totals[index] += value
                    for subtotal in subtotals:
                        subtotal[index] += value
            if not summary:
                for row in layout.row(values, self.display_value):
                    emit(row)

        self.work_areas.current.evaluate_records(record_row, *scope)
        if any(column.total for column in layout.columns):
            for subtotal in reversed(subtotals):
                emit(" " * layout.left + "** Subtotal **")
                for row in layout.row(subtotal, self.display_value):
                    emit(row)
            emit(" " * layout.left + "*** Total ***")
            for row in layout.row(totals, self.display_value):
                emit(row)
        if printer and "NOEJECT" not in flags and layout.options & 2:
            lines.append("\x0c")
        return lines

    def db_transfer(self, importing, name, fields, where, stop, count, record, driver, rest, format_name=None, quote='"'):
        area = self.work_areas.current
        if area.table is None:
            operation = "APPEND FROM" if importing else "COPY TO"
            return self.signal_error(operation, 2001, description="Workarea not in use", gencode=35,
                                     subsystem="DBCMD", substitute=False, default=True)
        driver = self.work_areas.transfer_driver(driver)
        while True:
            try:
                if importing:
                    self.db_append_from(area, name, fields, where, stop, count, record, driver, rest, format_name, quote)
                elif format_name:
                    self.work_areas.copy_to_text(name, fields, format_name, quote, self.area_condition(where),
                                                 self.area_condition(stop), count, record, rest)
                else:
                    self.work_areas.copy_to(name, fields, driver, self.area_condition(where),
                                            self.area_condition(stop), count, record, rest)
                return None
            except FieldTypeError:
                return self.signal_error("", 1020, description="Data type error", gencode=33,
                                         subsystem=area.driver, substitute=False)
            except TransferFileError as error:
                extension = ".TXT" if format_name else ".DBF"
                if not self.db_file_error(name, error.path, extension, 1001 if importing else 1004,
                                          create=not importing):
                    return None

    def db_append_from(self, area, name, fields, where, stop, count, record, driver, rest, format_name, quote):
        target = area.writable_table()
        if format_name:
            source_area = self.work_areas.text_transfer_source(name, fields, format_name, quote)
            count, record, rest = None, None, False
        else:
            source_area = self.work_areas.transfer_source(name, driver)
        with source_area as source:
            pairs = target.transfer_fields(source.area(), fields)
            # A shared source can be the destination. Do not re-read rows we append.
            limit = source.lastrec()
            condition = self.area_condition(stop)

            def within_source():
                return source.recno() <= limit and (condition is None or condition())

            def append_record():
                table = source.area()
                area.append_transfer_record(table, table.records[source.recno() - 1], pairs)

            source.evaluate_records(append_record, self.area_condition(where), within_source, count, record, rest)

    def db_aggregate(self, mode, expression=None, condition=None):
        total = count = 0
        value = self.area_action(expression)

        def accumulate():
            nonlocal total, count
            count += 1
            if value is not None:
                total += require_number(value())

        self.work_areas.current.evaluate_records(accumulate, self.area_condition(condition))
        if mode == "COUNT":
            return count
        if mode == "AVERAGE" and count:
            return Decimal(total) / Decimal(count)
        return total

    def scoped_aggregate(self, expressions, targets, mode, where, stop, count, record, rest):
        actions = [self.area_action(expression) for expression in expressions]
        for target in targets:
            target.value = 0
        records = 0

        def accumulate():
            nonlocal records
            records += 1
            if mode == "COUNT":
                targets[0].value += 1
            else:
                for target, action in zip(targets, actions):
                    target.value += require_number(action())

        self.work_areas.current.evaluate_records(accumulate, self.area_condition(where),
                                                 self.area_condition(stop), count, record, rest)
        if mode == "AVERAGE" and records:
            for target in targets:
                target.value = Decimal(target.value) / Decimal(records)

    def tbcolumn_new(self, heading, block, picture=None):
        if not isinstance(heading, str) or not isinstance(block, Block):
            raise RuntimeFault("TBCOLUMNNEW requires a character heading and a codeblock")
        if picture is not None:
            raise RuntimeFault("TBCOLUMNNEW PICTURE is outside the supported profile")
        return TBColumn(heading, block)

    def make_oop_system(self):
        current = self.find_memvar("OSYSTEM")
        if current is None or current.value is None:
            self.public["OSYSTEM"] = Cell(OopSystem(self.terminal))
            self.form.confirm = True

    def oop_wait_for_key(self, *args):
        Message(self.terminal).configure(*args).show()

    def unsupported_command(self, command):
        raise RuntimeFault(f"Unsupported Clipper operation: {command}")

    def signal_error(self, operation, subcode, args=None, *, description="Argument error", gencode=1,
                     substitute=True, subsystem="BASE", filename="", oscode=0, default=False, retry=False):
        error = ClipperError(ARGS=args, DESCRIPTION=description, GENCODE=gencode, SUBCODE=subcode,
                             OPERATION=operation, SUBSYSTEM=subsystem, CANSUBSTITUTE=substitute, SEVERITY=2,
                             FILENAME=filename, OSCODE=oscode, CANDEFAULT=default, CANRETRY=retry)
        result = self.eval(self.error_handler, error)
        if substitute or (default and result is False) or (retry and result is True):
            return result
        raise RuntimeFault(description)

    def superclass_block(self, class_name=None, message=None):
        for value in (class_name, message):
            if not isinstance(value, str):
                self.signal_error("UPPER", 1102, [value])
                return None
        return self.superclasses.super_block(class_name, message)

    def superclass_done(self, *args):
        # The DOS linker exposes this internal step of NewClassDef as a symbol.
        return self.signal_error("array assign", 1133, description="Bound error", gencode=2, substitute=False)

    def reject_superclass_method(self, name):
        try:
            self.eval(self.error_handler, ClipperError())
        except SequenceBreak:
            pass
        except RuntimeFault as error:
            if str(error):
                raise
            raise RuntimeFault(f"SuperClass protection violation: {name}") from None
        # The DOS library aborts even if the application's error handler returns or breaks.
        raise ProgramAbort()

    def db_use(self, *args):
        driver = args[1] if len(args) > 1 else None
        name = args[2] if len(args) > 2 else None
        if driver not in (None, "") and (not isinstance(driver, str) or driver.upper() not in RDD_DRIVERS):
            return self.signal_error("DBUSEAREA", 1015, list(args), subsystem="DBCMD", substitute=False)
        while True:
            try:
                self.work_areas.use(*args)
                self.network_error = False
                return True
            except FileNotFoundError:
                path = self.work_areas.paths.location(name, ".DBF", search=True)
                if not self.db_file_error(name, path, ".DBF", 1001):
                    return False
                # The failed open has already selected the new area.
                args = (False, *args[1:])

    def db_file_error(self, name, path, extension, subcode, *, create=False):
        spec = PureWindowsPath(name)
        if not spec.suffix:
            spec = spec.with_suffix(extension)
        return self.signal_error("", subcode, description="Create error" if create else "Open error",
                                 gencode=20 if create else 21,
                                 subsystem=self.work_areas.current.driver, filename=str(spec).upper(),
                                 oscode=2 if path.parent.is_dir() else 3,
                                 default=True, retry=True, substitute=False)

    def db_set_index(self, name):
        area = self.work_areas.current
        extension = area.index_extension()
        while True:
            try:
                return area.set_index(name)
            except FileNotFoundError:
                path = self.work_areas.paths.location(name, extension, search=True)
                if not self.db_file_error(name, path, extension, 1003):
                    return None

    @staticmethod
    def field_number(area, number):
        if area.table is None or type(number) not in NUMERIC_TYPES:
            return 0
        number = int(number)
        return number if 1 <= number <= len(area.table.fields) else 0

    def get_db_field(self, number):
        area = self.work_areas.current
        number = self.field_number(area, number)
        return area.field_get(number) if number else None

    def put_db_field(self, number, value):
        area = self.work_areas.current
        number = self.field_number(area, number)
        return self.put_field(area, number, value) if number else None

    def put_field(self, area, number, value):
        if area.read_only:
            return self.signal_error("", 1025, description="Write not allowed", gencode=39,
                                     subsystem=area.driver, substitute=False)
        try:
            return area.field_put(number, value)
        except FieldTypeError:
            return self.signal_error("", 1020, description="Data type error", gencode=33,
                                     subsystem="DBFNTX", substitute=False)

    def db_select_area(self, name):
        if isinstance(name, str) and not (name.isascii() and name.isdecimal()):
            while not self.work_areas.select(name):
                self.signal_error(name.upper()[:10], 1002, description="Alias does not exist",
                                  gencode=15, retry=True, substitute=False)
        return self.work_areas.select_area(name)

    def apply_binary(self, opcode, left, right):
        operation, subcode = OPERATOR_ERRORS[opcode]
        if opcode in ("DIVIDE", "MODULO") and type(right) in NUMERIC_TYPES and not right and type(left) in NUMERIC_TYPES:
            return self.signal_error(operation, 1340 if opcode == "DIVIDE" else 1341, [left, right],
                                     description="Zero divisor", gencode=5)
        if opcode in ("EQUAL", "COMPARE", "NOT_EQUAL") and left is not None and right is not None:
            if self.valtype(left) != self.valtype(right) and not (isinstance(left, str) and isinstance(right, str)):
                return self.signal_error(operation, subcode, [left, right])
        try:
            return binary(opcode, left, right, self.exact, self.decimal_places)
        except OperandFault:
            return self.signal_error(operation, subcode, [left, right])

    def array_get(self, array, index):
        if not isinstance(array, (list, SuperObject)):
            return self.signal_error("array access", 1068, [array])
        if type(index) not in NUMERIC_TYPES:
            return self.signal_error("array access", 1068, [array, index])
        offset = int(index) - 1
        if not 0 <= offset < len(array):
            return self.signal_error("array access", 1132, description="Bound error", gencode=2, substitute=False)
        return array[offset]

    def array_set(self, array, index, value):
        if not isinstance(array, (list, SuperObject)):
            self.signal_error("array assign", 1069, [value, array], substitute=False)
        if type(index) not in NUMERIC_TYPES:
            self.signal_error("array assign", 1069, [value, array, index], substitute=False)
        offset = int(index) - 1
        if not 0 <= offset < len(array):
            self.signal_error("array assign", 1133, description="Bound error", gencode=2, substitute=False)
        array[offset] = character_value(value)

    def make_class(self, key, name, parents, fields, methods, class_fields=None, class_methods=None,
                   metaclass=None):
        if key in self.classes:
            definition = self.classes[key]
            if definition is None:
                raise RuntimeFault(f"Cyclic inheritance involving {name}")
            return definition

        self.classes[key] = None
        try:
            if parents is None or isinstance(parents, str):
                parents = [parents] if parents is not None else []
            bases = []
            for parent in parents:
                base = self.invoke(parent, [])
                if not isinstance(base, ClassDefinition):
                    raise RuntimeFault(f"{parent} does not return a Class(y) class")
                bases.append(base)
            meta = self.invoke(metaclass, []) if metaclass is not None else None
            if metaclass is not None and (not isinstance(meta, ClassDefinition)
                                          or self.class_metaclass not in meta.lineage()):
                raise RuntimeFault(f"{metaclass} is not a Class(y) metaclass")
            definition = ClassDefinition(name, bases or [self.classy_object], fields, methods,
                                         class_fields, class_methods, meta, handle=self.next_class_handle)
            self.next_class_handle += 1
            self.classes[key] = definition
            if "INITCLASS" in definition.class_methods:
                routine = definition.class_methods["INITCLASS"][0]
                self.invoke_class_method(definition, definition, "INITCLASS", routine, [])
            return definition
        except BaseException:
            del self.classes[key]
            raise

    def run_method(self, instance, definition, target, args):
        routine = self.routines[target]
        return self.execute(routine["code"], routine["parameters"], [instance, *(args or ())],
                            {"@CLASS": Cell(definition)})

    def inspect_class_message(self, instance, declaration, name):
        debugger, self.debugger = self.debugger, None
        self.inspection_steps = 10_000
        try:
            return self.get_member(SuperReceiver(instance, declaration), name, (), Cell(declaration))
        except (RuntimeFault, SequenceBreak, ProgramQuit, ProgramAbort, ArithmeticError, LookupError,
                TypeError, ValueError, OSError) as error:
            raise ValueError(str(error) or "Class(y) inspector method stopped") from error
        finally:
            self.inspection_steps = None
            self.debugger = debugger

    def class_route(self, instance, declaration, kind, message, target):
        if kind == "local":
            return SuperReceiver(instance, declaration)
        if kind == "ancestor":
            base = declaration.message_base(message, target, class_member=isinstance(instance, ClassDefinition))
            return SuperReceiver(instance, base)
        if kind == "class":
            return (instance.metaclass or self.class_metaclass) if isinstance(instance, ClassDefinition) else (
                instance.definition)
        if target == "SENDER":
            return self.class_sender
        return self.get_member(instance, target, scope=Cell(declaration))

    def invoke_class_method(self, instance, declaration, name, routine, args):
        if callable(routine):
            return routine(self, instance, *(args or ()))
        if isinstance(routine, str):
            return self.run_method(instance, declaration, routine, args)
        kind, message, target, _ = routine
        if kind == "null":
            return None
        if kind == "deferred":
            class_name = instance.name if isinstance(instance, ClassDefinition) else instance.definition.name
            return self.report_class_error(class_name, 60, f"Message {name} should be implemented by subclass")
        if kind == "constructor":
            return self.new_class_instance(instance, args, initialize=True, initializer=message)
        if kind == "name-string":
            label = self.get_member(instance, "NAME", scope=Cell(declaration))
            return self.apply_binary("ADD", f"{self.class_string(instance)}: ", label)
        receiver = self.class_route(instance, declaration, kind, message, target)
        sender = self.class_sender
        if kind == "forward" and target != "SENDER":
            self.class_sender = instance
        try:
            return self.get_member(receiver, message, args, Cell(declaration))
        finally:
            self.class_sender = sender

    def call_super_method(self, instance, scope, name, args):
        parent = scope.value.parent
        is_class = isinstance(instance, ClassDefinition)
        default_initializer = "INITCLASS" if is_class else "INIT"
        if name == default_initializer:
            if parent is None:
                return
            lookup = parent.resolve_class_member if is_class else parent.resolve
            try:
                lookup(name)
            except UnknownMessage:
                # The implicit Class(y) base supplies a no-op initializer.
                if is_class or self.native_base(parent) is None:
                    return
        if parent is None:
            self.signal_error(name[:10], 1004, [instance, *args], description="No exported method", gencode=13)
        else:
            self.get_member(SuperReceiver(instance, parent), name, args, scope)

    def class_member(self, owner, name, args, scope):
        instance, start = class_receiver(owner)
        is_class = isinstance(instance, ClassDefinition)
        actual_class = (instance.metaclass or self.class_metaclass) if is_class else instance.definition
        if instance is self.symbol_class:
            if name == "NEW" and args and isinstance(args[0], str):
                return ClassSymbol(args[0].upper())
            if name not in ("CLASS", "CLASSH", "CLASSNAME"):
                return ClassSymbol(name)
        if name == "CLASS":
            return actual_class
        if name == "CLASSH":
            return actual_class.handle
        if name == "CLASSNAME":
            return actual_class.name
        if is_class and name == "NAME" and name not in instance.class_fields:
            return instance.name
        if name == "ISKINDOF" and args and isinstance(args[0], ClassDefinition):
            return args[0] in actual_class.lineage()
        if name == "PERFORM" and args and isinstance(args[0], (str, ClassSymbol)):
            message = args[0].name if isinstance(args[0], ClassSymbol) else args[0].upper()
            return self.class_member(owner, message, args[1:], scope)

        if is_class and name in ("NEW", "BASICNEW"):
            return self.new_class_instance(instance, args, name == "NEW")
        if name == "SUPER":
            origin = start if isinstance(owner, SuperReceiver) or scope is None else scope
            if origin.parent is None:
                raise UnknownMessage(name)
            return SuperReceiver(instance, origin.parent)
        try:
            lookup = start.resolve_class_member if is_class else start.resolve
            definition, visibility, routine, _ = lookup(name)
        except UnknownMessage:
            for ancestor in start.precedence[1:]:
                if ancestor.name.upper() == name:
                    return SuperReceiver(instance, ancestor)
            if name == "ASSTRING":
                return self.class_string(instance)
            if name == "ASEXPSTR":
                return self.class_member(owner, "ASSTRING", (), scope)
            if not is_class:
                native = self.native_base(start)
                if native is not None:
                    if name == "INIT":
                        return self.initialize_native(instance, native, args)
                    if instance.native is not None:
                        return self.native_member(instance, name, args)
            raise
        check_visibility(name, definition, visibility, scope)
        if routine is None:
            if args:
                raise UnknownMessage(name)
            return variable_storage(instance, definition, name)[variable_slot(instance, definition, name)]
        return self.invoke_class_method(instance, definition, name, routine, args)

    def class_string(self, instance):
        if isinstance(instance, ClassDefinition):
            return f"{instance.name} class"
        return f"{instance.definition.name} object"

    def class_error(self, owner, name, visibility=None, *, write=False):
        if isinstance(owner, (ClassInstance, ClassDefinition, SuperReceiver)):
            instance, _ = class_receiver(owner)
            class_name = instance.name + " class" if isinstance(instance, ClassDefinition) else instance.definition.name
        else:
            class_name = self.scalar_classes[self.valtype(owner)].name
        message = "_" + name[:9] if write else name[:10]
        subcode = {None: 20, "HIDDEN": 41, "PROTECTED": 42}[visibility]
        description = "Message not found" if visibility is None else f"Scope violation ({visibility.lower()})"
        return self.report_class_error(f"{class_name}:{message}", subcode, description)

    def report_class_error(self, operation, subcode, description):
        error = ClipperError(OPERATION=operation, SUBCODE=subcode, DESCRIPTION=description,
                             GENCODE=13, SUBSYSTEM="CLASS(Y)", SEVERITY=2)
        self.eval(self.error_handler, error)

    def new_class_instance(self, definition, args, initialize, initializer="INIT"):
        instance = ClassInstance(definition)
        if initialize:
            try:
                declaring, _, routine, _ = definition.resolve(initializer)
            except UnknownMessage:
                native = self.native_base(definition)
                if native is not None:
                    return self.initialize_native(instance, native, args)
            else:
                if routine is not None:
                    return self.invoke_class_method(instance, declaring, initializer, routine, args)
        return instance

    def native_base(self, definition):
        return next((base for base in definition.lineage()
                     if self.native_classes.get(base.name) is base), None)

    def initialize_native(self, instance, definition, args):
        values = [arg.value if isinstance(arg, Cell) else arg for arg in (args or ())]
        if definition.name == "ERROR":
            instance.native = ClipperError()
        elif definition.name == "TBCOLUMN":
            instance.native = self.tbcolumn_new(*values)
            instance.native.owner = instance
        elif definition.name == "TBROWSE":
            bounds = values or (0, 0, self.terminal.row_count - 1, self.terminal.column_count - 1)
            instance.native = CallbackBrowse(Database(), self.terminal, self.eval, *bounds, self.dates.render)
        elif definition.name == "GET":
            row, col, block, name, *options = values
            cell = GetBinding(block, self.eval)
            picture = options[0] if options else None
            instance.native = Get(row, col, cell, picture, None, dates=self.dates, name=name)
            if len(options) > 1 and isinstance(options[1], str):
                instance.native.set("COLORSPEC", options[1])
        return instance

    def native_member(self, instance, name, args):
        native = instance.native
        if isinstance(native, Get):
            values = [arg.value if isinstance(arg, Cell) else arg for arg in (args or ())]
            try:
                return native.send(name, values, self.terminal)
            except KeyError:
                raise UnknownMessage(name)
        if args and isinstance(native, TBrowse) and name == "ADDCOLUMN":
            args = [arg.native if isinstance(arg, ClassInstance) else arg for arg in args]
        result = self.get_member(native, name, args)
        if isinstance(result, TBColumn) and result.owner is not None:
            return result.owner
        return instance if result is native else result

    def member_reference(self, owner, name, scope):
        if isinstance(owner, Get):
            return Accessor(lambda: owner.get(name), lambda value: owner.set(name, value))
        if isinstance(owner, SuperObject):
            definition = owner.definition
            name = definition.setter_names.get(name[:9], definition.message_names.get(name, name))
            visibility = owner.definition.fields.get(name)
            inside = self.superclasses.inside_method(owner)
            if visibility is None:
                setter = "_" + name
                if setter in definition.methods:
                    return SetterResultReference(lambda: self.get_member(owner, name),
                                                  lambda value: self.get_member(owner, setter, [value]))
                raise RuntimeFault(f"No assignable SuperClass variable: {name}")
            if visibility != "E" and not inside:
                return SetterResultReference(lambda: self.get_member(owner, name), lambda value: "protected")
            return Accessor(lambda: owner.values[name], lambda value: owner.values.__setitem__(name, value))
        if isinstance(owner, (ClassDefinition, ClassInstance, SuperReceiver)):
            instance, start = class_receiver(owner)
            try:
                lookup = start.resolve_class_member if isinstance(instance, ClassDefinition) else start.resolve
                definition, visibility, routine, readonly = lookup(name)
                scope = scope.value if scope is not None else None
                if not readonly:
                    check_visibility(name, definition, visibility, scope)
                if isinstance(routine, list) and routine[3]:
                    kind, message, target, _ = routine
                    receiver = self.class_route(instance, definition, kind, message, target)
                    return self.member_reference(receiver, message, Cell(definition))
                if routine is None:
                    key = variable_slot(instance, definition, name)
                    values = variable_storage(instance, definition, name)
                    discard = (not self.legacy_shared_storage and isinstance(instance, ClassDefinition)
                               and definition in instance.lineage() and definition.is_shared(name))

                    def store_value(value):
                        if not discard:
                            values[key] = value
                        return value

                    if readonly:
                        def load():
                            if not has_visibility(definition, visibility, scope):
                                return self.class_error(owner, name, visibility)
                            return values[key]

                        def store(value):
                            write_visibility = "PROTECTED" if visibility == "EXPORT" else "HIDDEN"
                            # Class(y) 2.4b rejects writes to hidden READONLY fields even in the owner.
                            if visibility != "HIDDEN" and has_visibility(definition, write_visibility, scope):
                                return store_value(value)
                            return self.class_error(owner, name, write_visibility, write=True)

                        return SetterResultReference(load, store)
                    return Accessor(lambda: values[key], store_value)
            except ClassScopeError as error:
                scope_visibility = error.visibility
                return SetterResultReference(lambda: self.class_error(owner, name, scope_visibility),
                                              lambda value: self.class_error(owner, name, scope_visibility, write=True))
            except UnknownMessage:
                if (isinstance(instance, ClassInstance) and instance.native is not None
                        and self.native_base(start) is not None):
                    if isinstance(instance.native, Get):
                        native = instance.native
                        return Accessor(lambda: native.get(name), lambda value: native.set(name, value))
                    return self.member_reference(instance.native, name, None)
            return SetterResultReference(lambda: self.class_error(owner, name),
                                          lambda value: self.class_error(owner, name, write=True))
        owner = clipper_object(owner)
        return Accessor(lambda: owner.get(name), lambda value: owner.set(name, value))

    def get_member(self, owner, name, args=None, scope=None):
        if isinstance(owner, Get):
            return owner.get(name) if args is None else owner.send(name, args, self.terminal)
        if isinstance(owner, (ClassDefinition, ClassInstance, SuperReceiver)):
            try:
                return self.class_member(owner, name, args, scope.value if scope is not None else None)
            except ClassScopeError as error:
                return self.class_error(owner, error.args[0], error.visibility)
            except UnknownMessage as error:
                return self.class_error(owner, error.args[0])
        elif isinstance(owner, ClassSymbol):
            try:
                return self.symbol_member(owner, name, args)
            except UnknownMessage:
                pass
        elif isinstance(owner, SuperObject):
            definition = owner.definition
            name = definition.message_names.get(name, name)
            inside = self.superclasses.inside_method(owner)
            if name in definition.fields:
                return "protected" if definition.fields[name] == "P" and not inside else owner.values[name]
            method = definition.methods.get(name)
            if method is not None:
                if method.visibility != "E" and not inside:
                    self.reject_superclass_method(name)
                return self.superclasses.call_method(owner, method, args or ())
            if name == "CLASSNAME":
                return definition.name
            if name == "CLASSH":
                return definition.handle
        elif isinstance(owner, (TBrowse, TBColumn, ClipperError, OopObject)):
            try:
                if args is None:
                    return owner.get(name)
                if isinstance(owner, OopObject):
                    args = [arg.value if isinstance(arg, Cell) else arg for arg in args]
                return owner.send(name, args)
            except KeyError:
                pass
        elif self.classy_enabled and self.valtype(owner) in self.scalar_classes:
            try:
                return self.scalar_member(owner, name, args, scope)
            except ClassScopeError as error:
                return self.class_error(owner, error.args[0], error.visibility)
            except UnknownMessage as error:
                return self.class_error(owner, error.args[0])
        return self.signal_error(name[:10], 1004, [owner, *(args or ())],
                                 description="No exported method", gencode=13)

    def scalar_member(self, value, name, args, scope):
        definition = self.scalar_classes[self.valtype(value)]
        factory = "CSY" + definition.name
        if factory in self.routines:
            definition = self.invoke(factory, [])
            try:
                declaring, visibility, routine, _ = definition.resolve(name)
            except UnknownMessage:
                pass
            else:
                check_visibility(name, declaring, visibility, scope.value if scope is not None else None)
                if isinstance(routine, str):
                    return self.run_method(value, declaring, routine, args)
        if name == "CLASS":
            return definition
        if name == "CLASSH":
            return definition.handle
        if name == "CLASSNAME":
            return definition.name
        if name == "ISKINDOF" and args:
            return args[0] in definition.lineage()
        if name == "SIZE" and isinstance(value, (str, list)):
            return len(value)
        if name in ("EVAL", "EXEC"):
            return self.eval(value, *(args or ())) if isinstance(value, Block) else None
        if name == "COPY":
            return value.copy() if isinstance(value, list) else value
        raise UnknownMessage(name)

    def symbol_member(self, symbol, name, args):
        if name == "NAME":
            return symbol.name
        if name == "CLASS":
            return self.symbol_class
        if name == "CLASSH":
            return self.symbol_class.handle
        if name == "CLASSNAME":
            return self.symbol_class.name
        if name == "ISEQUAL" and args:
            return isinstance(args[0], ClassSymbol) and symbol.name == args[0].name
        if name == "EXEC":
            if symbol.name in self.routines or symbol.name in BUILTIN_NAMES:
                return self.invoke(symbol.name, args or [])
            return None
        if name == "PERFORM" and args and isinstance(args[0], ClassSymbol):
            return self.symbol_member(symbol, args[0].name, args[1:])
        raise UnknownMessage(name)

    def eval(self, block, *args):
        if isinstance(block, SuperBlock) and args and isinstance(args[0], SuperObject):
            return self.superclasses.call_method(args[0], block.method, args[1:])
        if not isinstance(block, Block):
            return self.signal_error("EVAL", 1004, [block, *args], description="No exported method", gencode=13)
        return self.execute(block.code, block.parameters, args, block.locals)

# The linker and VM use the same names.
BUILTINS = {
    **EXTEND_FUNCTIONS,
    **BLOB_FUNCTIONS,
    **RDD_INFO_FUNCTIONS,
    **ORDER_FUNCTIONS,
    **DBX_FUNCTIONS,
    **TOOLS_SETTINGS,
    **PRINTER_FUNCTIONS,
    "VOLUME": lambda vm, *args: set_volume(*args, report_error=vm.tools_settings.record_error),
    "DISKCHECK": lambda vm, *args: disk_check(*args, report_error=vm.tools_settings.record_error),
    "_PLYPPER_RCOOP_ERROR": rcoop_error_handler,
    "DISKSPEED": lambda vm, *args: 0,
    "CHYDONE": Runtime.superclass_done,
    "RANGECHECK": Runtime.range_check,
    "_PLYPPER_CLEAR_MEMORY": Runtime.clear_memory,
    "_PLYPPER_CLEAR_ALL": Runtime.clear_all,
    "_PLYPPER_SAVE_MEMORY": Runtime.save_memory,
    "_PLYPPER_RESTORE_MEMORY": Runtime.restore_memory,
    "_PLYPPER_SET_FORMAT": Runtime.set_format,
    "_PLYPPER_SAVE_SCREEN": Runtime.save_full_screen,
    "_PLYPPER_RESTORE_SCREEN": Runtime.restore_full_screen,
    "_PLYPPER_EJECT": lambda vm: vm.printer.eject(),
    "_PLYPPER_TEXT": Runtime.text_output,
    "_PLYPPER_TYPE": Runtime.type_file,
    "_PLYPPER_ACCEPT": Runtime.accept_line,
    "_PLYPPER_INPUT": lambda vm, prompt: vm.accept_line(prompt, mode=3),
    "_PLYPPER_DIR": Runtime.list_directory,
    "_PLYPPER_RUN": Runtime.run_host_command,
    "GMODE": Runtime.video_mode,
    "READKILL": lambda vm, enabled=None: vm.form.kill_read(enabled),
    "RADIOBUTTO": lambda vm, row, col, caption, value=None, *_: RadioButton(int(row), int(col), caption, value),
    "RADIOBUTTON": lambda vm, row, col, caption, value=None, *_: RadioButton(int(row), int(col), caption, value),
    "_PLYPPER_SET_FUNCTION": Runtime.set_function_key,
    "_PLYPPER_MEMO_BLOCK": lambda vm, size: vm.work_areas.set_memo_block(size),
    **OOP_FUNCTIONS,
    **TPC_FUNCTIONS,
    "DBEDIT": Runtime.dbedit,
    "DESKTOP": lambda vm: Desktop(vm.terminal),
    "PROMPTMENU": lambda vm: PromptMenu(vm.terminal),
    "MAKESYSTEM": Runtime.make_oop_system,
    "JANEIN": lambda vm, *args: yes_no(vm.terminal, *args),
    "EINGABE": Runtime.input_box,
    "WAITFORKEY": Runtime.oop_wait_for_key,
    "WINDOW": lambda vm: Window(vm.terminal),
    "MESSAGE": lambda vm: Message(vm.terminal),
    "DECISION": lambda vm: Decision(vm.terminal),
    "FILESELECT": file_select,
    "_PLYPPER_UNSUPPORTED_COMMAND": Runtime.unsupported_command,
    "DOSPARAM": lambda vm: " ".join(vm.program_arguments),
    "EXENAME": Runtime.exe_name,
    "USED": lambda vm: vm.work_areas.current.table is not None,
    "MEMOREAD": Runtime.memo_read,
    "MEMOWRIT": Runtime.memo_write,
    "SECONDS": Runtime.seconds,
    "TIME": lambda vm: vm.dos_clock.now().strftime("%H:%M:%S"),
    "SETCANCEL": Runtime.set_cancel,
    "GETSCRMODE": lambda vm: vm.terminal.get_dos_mode(),
    "SETSCRMODE": lambda vm, mode=None: vm.terminal.set_dos_mode(mode),
    "SHOWTIME": lambda vm, *args: vm.terminal.show_time(*args),
    "DEVPOS": device_position,
    "DEVOUT": device_output,
    "DEVOUTPICT": device_picture,
    "DISPOUT": display_output,
    "DISPOUTAT": display_at,
    "OUTSTD": standard_output,
    "OUTERR": lambda vm, *args: standard_output(vm, *args, error=True),
    "ALERT": alert,
    "PROW": lambda vm, *_: vm.printer.row,
    "PCOL": lambda vm, *_: vm.printer.col,
    "SETPRC": lambda vm, row, col: vm.printer.position(row, col),
    "SCROLL": lambda vm, *args: vm.terminal.scroll_rectangle(*map(int, args)),
    # The DOS NetWare detection path always reports a local, offline session.
    "NNETWORK": lambda vm: False,
    "NNETWHOAMI": lambda vm: "",
    "NNETSTAID": lambda vm: "",
    "NNETSTANUM": lambda vm: 0,
    "ISDBF": lambda vm, name=None: is_dbf(name),
    "RESTSCREEN": lambda vm, *args: vm.terminal.restore_screen(*args),
    "MEMOEDIT": Runtime.memo_edit,
    "ACHOICE": lambda vm, *args: achoice(vm.terminal, vm.evaluate_macro, vm.invoke, *args),
    **ARRAY_FUNCTIONS,
    "VERSION": Runtime.version,
    "ERRORLEVEL": Runtime.set_errorlevel,
    "ERRORBLOCK": Runtime.error_block,
    "ERRORNEW": lambda vm: ClipperError(),
    "CLASS": lambda vm: vm.class_metaclass,
    "OBJECT": lambda vm: vm.classy_object,
    "SCALAROBJECT": lambda vm: vm.scalar_base,
    "SYMBOL": lambda vm: vm.symbol_class,
    "SENDER": lambda vm: vm.class_sender,
    **{name: (lambda vm, name=name: vm.native_classes[name]) for name in ("ERROR", "GET", "TBCOLUMN", "TBROWSE")},
    "DBUSEAREA": Runtime.db_use,
    "DBSELECTAREA": Runtime.db_select_area,
    "DBSETINDEX": Runtime.db_set_index,
    "FIELDGET": Runtime.get_db_field,
    "FIELDPUT": Runtime.put_db_field,
    "FIELDBLOCK": Runtime.field_block,
    "FIELDWBLOCK": Runtime.field_work_area_block,
    "FIELDWBLOC": Runtime.field_work_area_block,
    "MEMVARBLOCK": Runtime.memvar_block,
    "MEMVARBLOC": Runtime.memvar_block,
    "_PLYPPER_FIELD_BLOCK_VALUE": Runtime.field_block_value,
    "_PLYPPER_MEMVAR_BLOCK_VALUE": Runtime.memvar_block_value,
    "BREAK": Runtime.break_sequence,
    "_PLYPPER_QUIT": Runtime.quit,
    "FCREATE": lambda vm, *args: vm.files.create(*args),
    "FOPEN": lambda vm, *args: vm.files.open(*args),
    "FWRITE": lambda vm, *args: vm.files.write(*args),
    "FCLOSE": lambda vm, handle: vm.files.close(handle),
    "FREADSTR": lambda vm, *args: vm.files.read_string(*args),
    "FSEEK": lambda vm, *args: vm.files.seek(*args),
    "TIMETOSEC": lambda vm, value=None: vm.dos_clock.time_seconds(value),
    "GETTIC": lambda vm: vm.dos_clock.ticks(),
    "SETTIC": lambda vm, enabled=False: vm.dos_clock.set_ticks(enabled),
    "GETSHARE": lambda vm: vm.tools_share, "SETSHARE": Runtime.set_tools_share,
    "DELETEFILE": lambda vm, *args: vm.tools_file_operation(False, *args),
    "RENAMEFILE": lambda vm, *args: vm.tools_file_operation(True, *args),
    "FERASE": lambda vm, name: vm.files.erase(name),
    "FRENAME": lambda vm, *args: vm.files.rename(*args),
    "NETERR": Runtime.net_error,
    "FERROR": lambda vm: vm.files.error,
    "_PLYPPER_COPY_FILE": Runtime.copy_file,
    "FILE": lambda vm, name: (isinstance(name, str) and bool(name)
                              and any(file_exists(path) for path in vm.work_areas.paths.candidates(name, ""))),
    "SET": Runtime.set_option,
    "SETPOS": lambda vm, row, col: vm.terminal.cursor(int(row), int(col)),
    "DISPBOX": lambda vm, *args: display_box(vm.terminal, *args),
    "_PLYPPER_CLEAR_RECTANGLE": lambda vm, *coords: vm.terminal.clear_rectangle(*map(int, coords)),
    "SETCURSOR": lambda vm, value=None, insert=None: vm.terminal.set_cursor_style(value),
    "SETLASTKEY": Runtime.tools_set_last_key,
    "CSETCURS": Runtime.tools_cursor_switch,
    "DSETTYPE": lambda vm: vm.terminal.typeahead,
    "KEYREAD": lambda vm: vm.keys.history_bytes().decode("cp437"),
    "GETKXLAT": lambda vm, *args: vm.keys.translation(*args),
    "SETKXLAT": lambda vm, *args: vm.keys.set_translation(*args),
    "GETKXTAB": lambda vm: vm.keys.translations(),
    "SETKXTAB": lambda vm, *args: vm.keys.set_table(*args),
    "KBDEMULATE": lambda vm, *args: vm.keys.emulate(*args),
    "SCANKEY": Runtime.scan_key,
    "KBDSTAT": lambda vm: vm.keys.status,
    "KBDTYPE": lambda vm: 2,
    "KBDDISABLE": lambda vm, enabled=True: vm.keyboard_switch(enabled),
    "KBDSPEED": lambda vm, *args: True,
    "SETBELL": lambda vm, *args: vm.terminal.set_bell(*args),
    "KSETCAPS": lambda vm, value=None: vm.terminal.lock_state(64, value),
    "KSETNUM": lambda vm, value=None: vm.terminal.lock_state(32, value),
    "KSETINS": lambda vm, value=None: vm.terminal.lock_state(128, value),
    "SHOWKEY": lambda vm, *args: vm.terminal.show_key(*args),
    "DSETKBIOS": lambda vm, value=None: vm.keys.toggle("extended", value),
    "DSETNOLINE": lambda vm, value=None: vm.keys.toggle("no_line", value),
    "DSETQFILE": lambda vm, value=None: vm.keys.toggle("quit_file", value),
    "SETQNAME": lambda vm, name=None: vm.keys.set_name(name),
    "DSETWINDOW": lambda vm, *args: False,
    "INPUTMODE": lambda vm, *args: vm.keys.mode,
    "KEYSEC": lambda vm, *args: vm.keys.schedule_interval(*args),
    "KEYTIME": lambda vm, *args: vm.keys.schedule_alarm(*args),
    "LASTKFUNC": lambda vm: vm.keys.source,
    "LASTKPROC": lambda vm: vm.keys.procedure,
    "LASTKLINE": lambda vm: vm.keys.line,
    "INKEYTRAP": Runtime.inkey_trap,
    "TRAPANYKEY": lambda vm, *args: vm.keys.trap("any", vm.routines, *args),
    "TRAPSHIFT": lambda vm, *args: vm.keys.trap("shift", vm.routines, *args),
    "TRAPINPUT": lambda vm, *args: vm.keys.trap("input", vm.routines, *args),
    "GETINPUT": Runtime.get_tool_input,
    "GETSECRET": lambda vm, *args: vm.get_tool_input(*args, secret=True),
    "READEXIT": lambda vm, value=None: vm.tools_logical_option(30, value),
    "READINSERT": lambda vm, value=None: vm.tools_logical_option(29, value),
    "KEYSEND": lambda vm, *args: vm.terminal.send_keys(*args),
    "MILLISEC": Runtime.tools_millisec,
    "WAITPERIOD": Runtime.tools_wait_period,
    "RAND": lambda vm, seed=None: vm.tools_random.next(seed),
    "RANDOM": lambda vm, signed=False: vm.tools_random.word(signed),
    "TEMPFILE": lambda vm, *args: vm.file_copies.temporary_file(*args),
    "TRUENAME": lambda vm, name=None: true_name(name),
    "SAVECURSOR": Runtime.save_cursor,
    "RESTCURSOR": Runtime.restore_cursor,
    "SETKEY": Runtime.set_key,
    "SAVESETKEY": Runtime.save_set_key,
    "RESTSETKEY": Runtime.restore_set_key,
    "SAVEGETS": Runtime.save_gets,
    "COUNTGETS": lambda vm: len(vm.tools_get_list()),
    "CURRENTGET": lambda vm: vm.form.active_index,
    "READMODAL": Runtime.read_get_fields,
    "GETFLDROW": lambda vm, field=None: vm.tools_get_field(field, "row", -1),
    "GETFLDCOL": lambda vm, field=None: vm.tools_get_field(field, "col", -1),
    "GETFLDVAR": lambda vm, field=None: vm.tools_get_field(field, "name", ""),
    "RESTGETS": Runtime.restore_gets,
    "_PLYPPER_KEYBOARD": lambda vm, text: vm.terminal.keyboard(text),
    "GETPREC": lambda vm: vm.trigonometry.precision,
    "SETPREC": lambda vm, *args: vm.trigonometry.set_precision(*args),
    "I2BIN": lambda vm, value: integer_to_binary(value, 2),
    "L2BIN": lambda vm, value: integer_to_binary(value, 4),
    "BIN2I": lambda vm, value: binary_to_integer(value, 2, signed=True),
    "BIN2L": lambda vm, value: binary_to_integer(value, 4, signed=True),
    "BIN2W": lambda vm, value: binary_to_integer(value, 2, signed=False),
    "STR": Runtime.str,
    "STRZERO": Runtime.strzero,
    "VAL": lambda vm, text: parse_number(text),
    "ROUND": lambda vm, value, places: rounded_number(require_number(value), int(places)),
    "ABS": Runtime.abs,
    "_PLYPPER_SET_DECIMALS": Runtime.set_decimals,
    "INT": lambda vm, value: int(require_number(value)),
    "MIN": lambda vm, left, right: left if binary("LESS", left, right, vm.exact) else right,
    "MAX": lambda vm, left, right: left if binary("GREATER", left, right, vm.exact) else right,
    "MEMORY": Runtime.memory,
    "LTRIM": Runtime.ltrim,
    "RTRIM": Runtime.rtrim, "TRIM": Runtime.rtrim,
    "CHR": Runtime.chr,
    "EVAL": Runtime.eval,
    "SPACE": Runtime.space,
    "LEN": Runtime.len,
    "SUBSTR": Runtime.substr,
    "AT": Runtime.at,
    "STRTRAN": Runtime.strtran,
    "SAVESCREEN": Runtime.savescreen,
    "ROW": Runtime.row,
    "COL": Runtime.col,
    "MAXROW": Runtime.maxrow,
    "MAXCOL": Runtime.maxcol,
    "SETMODE": Runtime.setmode,
    "SETCOLOR": lambda vm, *args: vm.terminal.set_color(*args),
    "COLORSELECT": lambda vm, slot=None, *_: vm.terminal.color_select(slot),
    "ISCOLOR": lambda vm, *_: vm.terminal.get_dos_mode() != 7,
    "NOSNOW": lambda vm, enabled=None, *_: vm.terminal.no_snow(enabled),
    "COLORSELEC": lambda vm, slot=None, *_: vm.terminal.color_select(slot),
    "ISDEFCOLOR": lambda vm, *_: vm.terminal.is_default_color(),
    "SETBLINK": lambda vm, enabled=None, *_: vm.terminal.set_blink(enabled),
    "DISPBEGIN": lambda vm, *_: vm.terminal.begin_display(),
    "DISPEND": lambda vm, *_: vm.terminal.end_display(),
    "DISPCOUNT": lambda vm, *_: vm.terminal.display_depth,
    "INKEY": Runtime.inkey,
    "_PLYPPER_WAIT": Runtime.wait_for_key,
    "ASC": Runtime.asc,
    "LASTKEY": Runtime.last_key,
    "NEXTKEY": Runtime.next_key,
    "UPDATED": Runtime.updated,
    "TBROWSENEW": lambda vm, *args: vm.new_class_instance(vm.native_classes["TBROWSE"], args, True),
    "TBROWSEDB": Runtime.tbrowse_db,
    "TBCOLUMNNEW": Runtime.tbcolumn_new,
    "DBSETFILTER": Runtime.dbsetfilter,
    "DBSETRELATION": Runtime.dbsetrelation,
    "ORDSETRELATION": Runtime.order_set_relation,
    "ORDSETRELA": Runtime.order_set_relation,
    "DBEVAL": Runtime.db_eval,
    "_PLYPPER_DB_TRANSFER": Runtime.db_transfer,
    "_PLYPPER_DB_SORT": Runtime.db_sort,
    "_PLYPPER_DB_AGGREGATE": Runtime.scoped_aggregate,
    "_PLYPPER_DBTOTAL": Runtime.db_total,
    "_PLYPPER_DBJOIN": Runtime.db_join,
    "_PLYPPER_DBUPDATE": Runtime.db_update,
    "_PLYPPER_DBLIST": Runtime.db_list,
    "_PLYPPER_PRINT_FORM": Runtime.print_form,
    "_PLYPPER_COUNT": lambda vm, condition=None: vm.db_aggregate("COUNT", condition=condition),
    "_PLYPPER_SUM": lambda vm, *args: vm.db_aggregate("SUM", *args),
    "_PLYPPER_AVERAGE": lambda vm, *args: vm.db_aggregate("AVERAGE", *args),
    "_PLYPPER_LOCATE": Runtime.locate,
    "CENTER": Runtime.center,
    "VALTYPE": Runtime.valtype,
    "TRANSFORM": Runtime.transform,
    "PCOUNT": lambda vm: vm.argument_counts[-1] if vm.argument_counts else 0,
    "TYPE": Runtime.type_of_expression,
    "DATE": lambda vm: vm.dos_clock.date(),
    "SETDATE": lambda vm, *args: vm.dos_clock.set_date(*args),
    "SETTIME": lambda vm, *args: vm.dos_clock.set_time(*args),
    "CTOD": lambda vm, value: vm.dates.parse(value),
    "DTOC": lambda vm, value: vm.dates.render(value),
    "DTOS": lambda vm, value: value.dbf_text(),
    "DESCEND": descend,
    "DAY": lambda vm, value: date_part(value, "day"),
    "MONTH": lambda vm, value: date_part(value, "month"),
    "YEAR": lambda vm, value: date_part(value, "year"),
    "DOW": lambda vm, value: weekday(value),
    "CDOW": lambda vm, value: date_name(value, month=False),
    "CMONTH": lambda vm, value: date_name(value, month=True),
    "DMY": lambda vm, value=None, dotted=False: vm.dates.render_named_month(
        value, month_first=False, dotted=dotted,
    ),
    "MDY": lambda vm, value=None: vm.dates.render_named_month(value, month_first=True),
    "_PLYPPER_DATE_STYLE": lambda vm, style: vm.dates.set_style(style),
    "_PLYPPER_DATE_FORMAT": lambda vm, pattern: vm.dates.set_format(pattern),
    "_PLYPPER_SET_CENTURY": lambda vm, value: vm.dates.set_century(value),
    "_PLYPPER_SET_EPOCH": lambda vm, year: vm.dates.set_epoch(year),
    "QOUT": Runtime.qout,
    "QQOUT": Runtime.qqout,
    "EMPTY": Runtime.empty,
    "ALLTRIM": Runtime.alltrim,
    "UPPER": lambda vm, text: vm.case_text(text, True),
    "LOWER": lambda vm, text: vm.case_text(text, False),
    "LEFT": lambda vm, text, length: text[:max(0, int(require_number(length)))],
    "RIGHT": lambda vm, text, length: text[max(0, len(text) - max(0, int(require_number(length)))):],
    **dict.fromkeys(("REPLICATE", "REPL"), lambda vm, text, count: text * int(require_number(count))),
    "CSETALL": Runtime.tools_all,
    "CSETDATE": lambda vm, *args: vm.tools_date_format(),
    "CSETDECI": lambda vm, *args: vm.decimal_places,
    "CSETDEFA": lambda vm, *args: vm.work_areas.paths.default,
    "CSETPATH": lambda vm, *args: vm.work_areas.paths.search,
    "CSETKEY": Runtime.tools_key_name,
    "_SAVEKEY": Runtime.save_named_keys,
    "_RESTKEY": Runtime.restore_named_keys,
    "_S87KEYS": lambda vm: None,
    "_CLEARKEYR": lambda vm: vm.keys.history.clear(),
    "NUMFKEY": lambda vm: 48,
    "CSETCENT": Runtime.tools_century,
    **{
        name: lambda vm, value=None, *, option=option: vm.tools_logical_option(option, value)
        for name, option in TOOLS_LOGICAL_OPTIONS.items()
    },
    "CSETREF": Runtime.csetref,
    "NUMCOUNT": Runtime.numcount,
    "FILESEEK": lambda vm, *args: vm.file_search.seek(*args),
    "DIRECTORY": lambda vm, *args: vm.file_search.directory(*args),
    "SAVEFSEEK": lambda vm: vm.file_search.save(),
    "RESTFSEEK": lambda vm, *args: vm.file_search.restore(*args),
    "FILENAME": lambda vm, *args: vm.file_search.current.name,
    "FILEATTR": lambda vm, *args: vm.file_search.result("attributes", *args),
    "FILESIZE": lambda vm, *args: vm.file_search.result("size", *args),
    "FILEDATE": lambda vm, *args: vm.file_search.result("date", *args),
    "FILETIME": lambda vm, *args: vm.file_search.result("time", *args),
    "FILECOPY": lambda vm, *args: vm.file_copies.copy(*args),
    "FILECOPEN": lambda vm: vm.file_copies.is_open(),
    "FILECCLOSE": lambda vm: vm.file_copies.close(),
    "FILECCONT": lambda vm, destination: vm.file_copies.continue_to(destination),
    "FILECDATI": lambda vm, *args: vm.file_copies.timestamp(*args),
    "FILEAPPEND": lambda vm, *args: vm.file_copies.append(*args),
    "CSETSAFETY": lambda vm, *args: vm.file_copies.safety(*args),
    "SETFCREATE": lambda vm, *args: vm.file_copies.creation_attributes(*args),
    "STRFILE": lambda vm, *args: vm.file_copies.write_string(*args),
    "FILEDELETE": lambda vm, *args: delete_files(*args),
    "SCREENFILE": screen_file,
    "FILECHECK": lambda vm, *args: file_check(*args),
    "FILEMOVE": lambda vm, source, destination: vm.tools_settings.dos_result(move_file(source, destination)),
    "DIRCHANGE": lambda vm, name: vm.tools_settings.dos_result(vm.directories.change(name)),
    "DIRMAKE": lambda vm, name: vm.tools_settings.dos_result(vm.directories.make(name)),
    "DIRREMOVE": lambda vm, name: vm.tools_settings.dos_result(vm.directories.remove(name)),
    "DIRNAME": lambda vm, *args: vm.directories.name(*args),
    "DISKNAME": lambda vm: disk_name(),
    "DISKCHANGE": lambda vm, *args: change_disk(vm.directories, *args),
    "DISKFREE": lambda vm, *args: disk_capacity(*args, free=True),
    "DISKTOTAL": lambda vm, *args: disk_capacity(*args),
    "DISKREADY": lambda vm, *args: vm.system.ready(*args),
    "DISKREADYW": lambda vm, *args: vm.system.ready(*args, writable=True),
    "DISKSTAT": lambda vm, *_: vm.system.disk_status,
    "FLOPPYTYPE": lambda vm, *args: floppy_type(*args),
    "DRIVETYPE": lambda vm, *args: drive_type(*args),
    "DISKTYPE": lambda vm, *args: disk_type(*args),
    "NETDISK": lambda vm, *args: net_disk(*args),
    "NUMDISKL": lambda vm: logical_disks(),
    "NUMDISKF": lambda vm: physical_disks(floppy=True),
    "NUMDISKH": lambda vm: physical_disks(),
    "NUMFILES": lambda vm: file_handle_limit(),
    "FILESMAX": lambda vm: file_handle_limit(),
    "FILESFREE": lambda vm: max(0, file_handle_limit() - vm.files.FIRST_USER_HANDLE - len(vm.files.handles)
                               - int(vm.file_copies.is_open())),
    "VOLSERIAL": lambda vm, *args: volume_serial(*args),
    "GETCOUNTRY": lambda vm: get_country(),
    "OSVER": lambda vm: os_version(),
    "ENVPARAM": lambda vm: environment_text(),
    "GETENV": lambda vm, *args: get_environment(*args),
    "SSETBREAK": lambda vm, *args: vm.system.switch("break_enabled", *args),
    "SSETVERIFY": lambda vm, *args: vm.system.switch("verify_enabled", *args),
    "SETFATTR": lambda vm, *args: set_file_attributes(*args),
    "SETFDATI": lambda vm, *args: set_file_datetime(*args),
    "FILEVALID": lambda vm, *args: file_valid(*args),
    "TOKEN": lambda vm, *args: vm.tokens.select_token(*args),
    "TOKENSEP": lambda vm, *args: vm.tokens.separator(*args),
    "SAVETOKEN": lambda vm: vm.tokens.save(),
    "RESTTOKEN": lambda vm, *args: vm.tokens.restore(*args),
    "TOKENNEXT": lambda vm, *args: vm.tokens.next(*args),
    "TOKENAT": lambda vm, *args: vm.tokens.at(*args),
    "TOKENEND": lambda vm: vm.tokens.ended(),
}

BUILTIN_NAMES = ({"_PLYPPER_DIO52_SCOREBOARD"} | DIO_RUNTIME.keys() | set().union(*DIO_PROFILES.values()) | REICOM_FUNCTIONS.keys() | RCOOP_FUNCTIONS.keys() | BUILTINS.keys() | {"FREAD", "STRSWAP", "TOKENINIT", "DATATYPE"} | DATABASE_FUNCTIONS.keys() | WORK_AREA_FUNCTIONS.keys()
                 | TOOLS_FUNCTIONS.keys() | SEARCH_FUNCTIONS.keys() | SCREEN_FUNCTIONS.keys() | TRIGONOMETRY.keys()
                 | BASECLS_FUNCTIONS.keys() | OBJECTDB_FUNCTIONS.keys() | SUPERCLASS_FUNCTIONS.keys() | FLIPPER_FUNCTIONS.keys() | {"SUPERBLOCK"})
