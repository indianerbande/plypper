"""Lower the supported Clipper statements and expressions to stack bytecode."""

from dataclasses import dataclass, field, replace
from itertools import chain
from pathlib import Path

from .preprocessor import Preprocessor, STANDARD_HEADER, spell
from .rdd_registry import STARTUP_DRIVERS
from .syntax import CompileError, Diagnostic, Location, Tokens, tokenize


FORMAT = "plypper-bytecode"
FORMAT_VERSION = 5
OPERATORS = {
    ".OR.": (1, "JUMP_TRUE"),
    ".AND.": (2, "JUMP_FALSE"),
    "<": (4, "LESS"), ">": (4, "GREATER"),
    "<=": (4, "LESS_EQUAL"), "=<": (4, "LESS_EQUAL"),
    ">=": (4, "GREATER_EQUAL"), "=>": (4, "GREATER_EQUAL"),
    "==": (4, "EQUAL"), "=": (4, "COMPARE"), "$": (4, "CONTAINS"),
    "<>": (4, "NOT_EQUAL"), "!=": (4, "NOT_EQUAL"), "#": (4, "NOT_EQUAL"),
    "+": (5, "ADD"), "-": (5, "SUBTRACT"),
    "*": (6, "MULTIPLY"), "/": (6, "DIVIDE"), "%": (6, "MODULO"),
    "^": (8, "POWER"), "**": (8, "POWER"),
}
CONTROL_KEYWORDS = {
    "IF", "ELSEIF", "ELSE", "ENDIF", "DO", "WHILE", "ENDDO", "CASE", "OTHERWISE", "ENDCASE",
    "FOR", "NEXT", "EXIT", "LOOP",
}
ASSIGNMENTS = {
    ":=": None, "+=": "ADD", "-=": "SUBTRACT", "*=": "MULTIPLY", "/=": "DIVIDE",
    "%=": "MODULO", "^=": "POWER", "**=": "POWER",
}
REFERENCE_OPCODES = {
    "GET_LOCAL": "REF_LOCAL", "GET_MEMVAR": "REF_ASSIGN_MEMVAR", "GET_NAME": "REF_ASSIGN_NAME",
    "MACRO_EVAL": "REF_MACRO",
    "GET_INDEX": "REF_INDEX", "GET_MEMBER": "REF_MEMBER", "GET_FIELD": "REF_FIELD",
    "GET_DYNAMIC_FIELD": "REF_DYNAMIC_FIELD",
    "GET_SELECTED_FIELD": "REF_SELECTED_FIELD",
    "GET_FILE_STATIC": "REF_FILE_STATIC",
}
FILE_STATIC_OPCODES = {
    "INIT_FILE_STATIC": "FILE_STATIC_SLOT", "GET_FILE_STATIC": "GET_MEMVAR",
    "SET_FILE_STATIC": "SET_MEMVAR", "REF_FILE_STATIC": "REF_MEMVAR",
}
USE_OPTIONS = {"VIA", "ALIAS", "NEW", "EXCLUSIVE", "SHARED", "READONLY", "INDEX"}
TRANSFER_CLAUSES = {
    spelling: name
    for name in ("FROM", "TO", "FIELDS", "FOR", "WHILE", "NEXT", "RECORD", "REST", "ALL", "VIA", "SDF", "DELIMITED")
    for spelling in (name, name[:4])
}
TRANSFER_SCOPES = {"NEXT", "RECORD", "REST", "ALL"}
RECORD_CLAUSES = TRANSFER_SCOPES | {"FOR", "WHILE"}


@dataclass
class Routine:
    name: str
    parameters: list
    code: list
    module: Path
    static: bool
    initializer: bool = False
    locations: dict[int, Location] = field(default_factory=dict)
    lifecycle: str | None = None
    announcement: str | None = None
    dependencies: list[str] = field(default_factory=list)
    variable_symbols: set[str] = field(default_factory=set)
    classy: bool = False


@dataclass
class Control:
    kind: str
    location: Location
    start: int
    branch: int | None = None
    alternate: bool = False
    unreachable: bool = False
    constant_branch_taken: bool = False
    exits: list = field(default_factory=list)
    continues: list = field(default_factory=list)
    counter: str | None = None
    limit: list = field(default_factory=list)
    step: list = field(default_factory=list)


class RoutineCompiler:
    def __init__(self, kind, name, parameters, module, static, diagnostics, warnings, module_statics=None):
        self.kind = kind
        self.routine = Routine(name, parameters, [], module, static)
        self.code = self.routine.code
        self.locals = set(parameters)
        self.module_statics = module_statics if module_statics is not None else set()
        self.declared_memvars = set()
        self.fields = {}
        self.controls = []
        self.executable_statement = False
        self.dynamic_parameters = False
        self.dio_dialect = False
        self.method = False
        self.diagnostics = diagnostics
        self.warnings = warnings

    def warn(self, location, code, message):
        if self.warnings:
            self.diagnostics.append(Diagnostic(location, "Warning", code, message))

    def statement(self, tokens):
        location = tokens.location
        keyword = tokens.peek().value
        start = len(self.code)
        reachable = not any(control.unreachable for control in self.controls)
        if self.controls:
            control = self.controls[-1]
            if (control.kind == "CASE" and control.branch is None and not control.alternate
                    and keyword not in ("CASE", "OTHERWISE", "ENDCASE")):
                raise CompileError(location)
        if keyword in ("LOCAL", "MEMVAR", "STATIC"):
            tokens.take()
            self.declaration(keyword, tokens)
        elif keyword == "FIELD" and (len(tokens.items) < 2 or tokens.items[1].value != "->"):
            tokens.take()
            self.field_declaration(tokens)
        elif tokens.accept("PARAMETERS") or tokens.accept("PARAMETER"):
            if self.executable_statement or self.dynamic_parameters or self.routine.parameters:
                raise CompileError(location)
            self.dynamic_parameters = True
            parameters = [tokens.take("name")]
            while tokens.accept(","):
                parameters.append(tokens.take("name"))
            self.code.append(["PARAMETERS", parameters])
        else:
            self.executable_statement = True
            if tokens.accept("PRIVATE") or tokens.accept("DECLARE"):
                self.declaration("PRIVATE", tokens)
            elif tokens.accept("PUBLIC"):
                self.declaration("PUBLIC", tokens)
            elif keyword == "STORE" and self.command_argument(tokens):
                tokens.take()
                self.store_statement(tokens)
            elif keyword in ("ACCEPT", "INPUT") and self.command_argument(tokens):
                tokens.take()
                self.input_statement(tokens, evaluate=keyword == "INPUT")
            elif keyword in ("DISPLAY", "LIST") and (len(tokens.items) == 1 or self.command_argument(tokens)):
                tokens.take()
                self.list_statement(tokens, display=keyword == "DISPLAY")
            elif keyword in ("SAVE", "RESTORE") and len(tokens.items) > 1 and tokens.items[1].value in ("TO", "FROM"):
                self.memory_statement(tokens)
            elif keyword == "CALL" and self.command_argument(tokens):
                tokens.take()
                name = tokens.take("name")
                if tokens.accept("("):
                    tokens.expect(")")
                count = self.do_arguments(tokens) if tokens.accept("WITH") else 0
                self.code.extend((["CALL", name, count], ["POP"]))
            elif keyword in ("RUN", "!") and self.command_argument(tokens):
                tokens.take()
                self.run_statement(tokens)
            elif keyword in ("REPORT", "LABEL") and len(tokens.items) > 1 and tokens.items[1].value == "FORM":
                self.print_form_statement(tokens)
            elif keyword == "TEXT" and tokens.items[-1].kind == "text":
                tokens.take()
                self.text_statement(tokens)
            elif tokens.accept("RELEASE"):
                if tokens.accept("ALL"):
                    exclude = tokens.accept("EXCEPT")
                    if exclude or tokens.accept("LIKE"):
                        self.file_argument(tokens, self.code)
                    else:
                        self.code.append(["CONST", "*"])
                    self.code.append(["RELEASE_PATTERN", exclude])
                else:
                    while True:
                        following = tokens.items[tokens.offset + 1:tokens.offset + 2]
                        qualified = tokens.peek().value in ("MEMVAR", "M") and following and following[0].value == "->"
                        if qualified:
                            self.code.append(["CONST", tokens.take() + tokens.take()])
                        if self.dynamic_name(tokens, self.code, self.locals):
                            if qualified:
                                self.code.append(["ADD"])
                            self.code.append(["RELEASE_DYNAMIC"])
                        elif qualified:
                            self.code.extend((["CONST", tokens.take("name")], ["ADD"], ["RELEASE_DYNAMIC"]))
                        else:
                            self.code.append(["RELEASE", tokens.take("name")])
                        if not tokens.accept(","):
                            break
            elif keyword in CONTROL_KEYWORDS or (
                keyword == "END" and self.controls and self.controls[-1].kind in ("WHILE", "CASE", "IF")
            ):
                self.control_statement(tokens)
            elif tokens.accept("SEEK"):
                self.expression(tokens, self.code, self.locals)
                soft = tokens.accept("SOFTSEEK")
                last = tokens.accept("LAST")
                if last and not soft:
                    soft = tokens.accept("SOFTSEEK")
                if last or soft:
                    self.code.append(["CONST", True if soft else None])
                if last:
                    self.code.append(["CONST", True])
                self.code.extend((["CALL", "DBSEEK", 3 if last else 2 if soft else 1], ["POP"]))
            elif keyword == "FIND" and self.command_argument(tokens):
                tokens.take()
                self.file_argument(tokens, self.code)
                self.code.extend((["CALL", "DBSEEK", 1], ["POP"]))
            elif keyword == "SET" and (len(tokens.items) < 2 or tokens.items[1].value != "("):
                tokens.take()
                self.set_statement(tokens)
            elif tokens.accept("CLS"):
                self.code.append(["SCREEN_CLEAR"])
            elif keyword == "CLEAR" and len(tokens.items) == 2 and tokens.items[1].value in ("GETS", "ALL"):
                tokens.take()
                if tokens.take() == "ALL":
                    self.code.extend((["CALL", "_PLYPPER_CLEAR_ALL", 0], ["POP"]))
                self.warn_getlist(location, reads=0, cleared=True)
                self.code.append(["CLEAR_GETS"])
            elif (keyword == "@" and len(tokens.items) > 1 and tokens.items[1].value != ":"
                  and tokens.accept("@")):
                self.screen_statement(tokens)
            elif keyword == "MENU" and len(tokens.items) > 1 and tokens.items[1].value == "TO":
                tokens.take()
                tokens.expect("TO")
                self.menu_statement(tokens)
            elif tokens.accept("READ"):
                save = tokens.accept("SAVE")
                self.warn_getlist(location, reads=1, cleared=not save)
                self.code.append(["READ_GETS", save])
            elif tokens.accept("INDEX"):
                self.index_statement(tokens)
            elif keyword == "REINDEX" and len(tokens.items) > 1 and tokens.items[1].value in ("EVAL", "EVERY", "NOOPTIMIZE"):
                tokens.take()
                self.reindex_statement(tokens)
            elif keyword in ("USE", "_PLYPPER_CT_USE"):
                tokens.take()
                self.use_statement(tokens, tools=keyword == "_PLYPPER_CT_USE")
            elif (keyword in ("COPY", "APPE", "APPEN", "APPEND")
                  and len(tokens.items) > 1 and tokens.items[1].kind == "name"):
                tokens.take()
                self.transfer_statement(tokens, importing=keyword != "COPY")
            elif tokens.accept("REPLACE"):
                everything = tokens.accept("ALL")
                action = []
                self.replace_fields(tokens, action)
                if everything or tokens.peek().kind != "end":
                    self.scoped_action(tokens, action)
                else:
                    self.extend_expression(action)
            elif keyword == "DELETE" and len(tokens.items) > 1 and tokens.items[1].value == "TAG":
                tokens.take()
                tokens.take()
                self.delete_tags(tokens)
            elif keyword in ("DELETE", "RECALL") and len(tokens.items) > 1 and tokens.items[1].value in RECORD_CLAUSES:
                tokens.take()
                self.scoped_action(tokens, [["CALL", "DBDELETE" if keyword == "DELETE" else "DBRECALL", 0], ["POP"]])
            elif keyword in ("COUNT", "SUM", "AVERAGE") and self.command_argument(tokens):
                tokens.take()
                self.aggregate_statement(tokens, keyword)
            elif keyword == "LOCATE" and (len(tokens.items) == 1 or tokens.items[1].value in RECORD_CLAUSES):
                tokens.take()
                self.emit_record_scope(self.record_scope(tokens, RECORD_CLAUSES))
                self.code.extend((["CALL", "_PLYPPER_LOCATE", 5], ["POP"]))
            elif keyword == "SORT" and len(tokens.items) > 1 and tokens.items[1].value in ("ON", "TO"):
                tokens.take()
                self.sort_statement(tokens)
            elif keyword == "TOTAL" and len(tokens.items) > 1 and tokens.items[1].value in ("ON", "TO"):
                tokens.take()
                self.total_statement(tokens)
            elif keyword == "JOIN" and len(tokens.items) > 1 and tokens.items[1].value == "WITH":
                tokens.take()
                self.join_statement(tokens)
            elif keyword == "UPDATE" and len(tokens.items) > 1 and tokens.items[1].value == "FROM":
                tokens.take()
                self.update_statement(tokens)
            elif keyword in ("BEGIN", "RECOVER", "END", "ENDSEQUENCE"):
                self.sequence_statement(tokens)
            elif tokens.accept("BREAK"):
                if tokens.peek().kind == "end":
                    self.code.append(["CONST", None])
                else:
                    if [item.value for item in tokens.items[tokens.offset:]] == ["(", ")"]:
                        raise CompileError(location, "Syntax error: ')'", "C2001")
                    self.expression(tokens, self.code, self.locals)
                self.code.extend((["CALL", "BREAK", 1], ["POP"]))
            elif tokens.accept("RETURN"):
                self.return_statement(tokens)
            elif (tokens.peek().kind == "name" and tokens.offset + 1 < len(tokens.items)
                  and tokens.items[tokens.offset + 1].value in (":=", "=")):
                name = tokens.take("name")
                tokens.take()
                self.expression(tokens, self.code, self.locals)
                self.store(name, location)
            else:
                self.expression(tokens, self.code, self.locals, statement=True)
                self.code.append(["POP"])
        tokens.finish()
        if reachable:
            self.routine.variable_symbols.update(variable_names(self.code[start:]))
        if len(self.code) > start and keyword not in ("CASE", "ELSEIF", "ELSE", "OTHERWISE", "END", "ENDDO"):
            self.routine.locations.setdefault(start, location)

    @staticmethod
    def command_argument(tokens):
        return len(tokens.items) > 1 and tokens.items[1].value not in ("=", ":=", ":")

    def sequence_statement(self, tokens):
        keyword = tokens.take()
        if keyword == "BEGIN":
            tokens.expect("SEQUENCE")
            self.controls.append(Control("SEQUENCE", tokens.location, len(self.code)))
            self.code.append(["SEQUENCE", None, None])
            return
        if not self.controls or self.controls[-1].kind != "SEQUENCE":
            raise CompileError(tokens.location)
        control = self.controls[-1]
        instruction = self.code[control.start]
        if keyword == "RECOVER":
            if control.alternate:
                raise CompileError(tokens.location)
            control.alternate = True
            instruction[1] = len(self.code)
            if tokens.accept("USING"):
                self.store(tokens.take("name"), tokens.location)
            else:
                self.code.append(["POP"])
            return
        if keyword == "END":
            tokens.accept("SEQUENCE")
        self.controls.pop()
        instruction[2] = len(self.code)
        if not control.alternate:
            instruction[1] = instruction[2]

    def set_statement(self, tokens):
        setting = tokens.take("name")
        if setting in ("DEFAULT", "PATH"):
            tokens.expect("TO")
            self.code.append(["CONST", 7 if setting == "DEFAULT" else 6])
            if tokens.peek().kind == "end":
                self.code.append(["CONST", ""])
            else:
                self.file_argument(tokens, self.code, stop={","} if setting == "PATH" else ())
                if setting == "PATH" and tokens.peek().value == ",":
                    tokens.offset = len(tokens.items)
            self.code.extend((["CALL", "SET", 2], ["POP"]))
            return
        if setting == "FORMAT":
            tokens.expect("TO")
            block = None
            if tokens.peek().kind != "end":
                name = tokens.take("name")
                block = [["CALL", name, 0], ["RETURN"]]
            self.code.extend((["CLOSURE", [], block] if block else ["CONST", None],
                              ["CALL", "_PLYPPER_SET_FORMAT", 1], ["POP"]))
            return
        value = tokens.take("name")
        if setting not in ("SOFTSEEK", "CONFIRM", "ESCAPE", "EXACT", "SCOREBOARD") or value not in ("ON", "OFF"):
            raise CompileError(tokens.location)
        if setting == "SOFTSEEK":
            self.code.append(["SET_SOFTSEEK", value == "ON"])
        elif setting == "EXACT":
            self.code.append(["SET_EXACT", value == "ON"])
        else:
            self.code.append(["SET_READ_OPTION", setting, value == "ON"])

    def file_argument(self, tokens, code, stop=(), *, single_name=False):
        if tokens.accept("&"):
            self.macro_source(tokens, code, self.locals)
            return
        if tokens.peek().kind == "string" or tokens.peek().value == "(":
            self.expression(tokens, code, self.locals)
            return
        if tokens.peek().value == ",":
            raise CompileError(tokens.location)
        previous = tokens.peek()
        items = [tokens.take(preserve_case=True)]
        while tokens.peek().kind != "end" and tokens.peek().value not in stop:
            current = tokens.peek()
            if (single_name and previous.kind != "symbol" and current.kind != "symbol"
                    and current.column > previous.column + len(spell(previous))):
                raise CompileError(tokens.location)
            items.append(tokens.take(preserve_case=True))
            previous = current
        code.append(["CONST", "".join(items)])

    def transfer_statement(self, tokens, *, importing):
        direction = "FROM" if importing else "TO"
        clauses = {}
        while tokens.peek().kind != "end":
            clause = TRANSFER_CLAUSES.get(tokens.take("name"))
            if (clause is None or clause in clauses or (clause in ("FROM", "TO") and clause != direction)
                    or (clause in TRANSFER_SCOPES and TRANSFER_SCOPES.intersection(clauses))):
                raise CompileError(tokens.location)
            code = clauses[clause] = []
            if clause == direction:
                self.file_argument(tokens, code, TRANSFER_CLAUSES, single_name=True)
            elif clause == "FIELDS":
                fields = [tokens.take("name")]
                while tokens.accept(","):
                    fields.append(tokens.take("name"))
                code.append(["CONST", fields])
            elif clause in ("FOR", "WHILE"):
                block = []
                self.expression(tokens, block, self.locals)
                block.append(["RETURN"])
                code.append(["CLOSURE", [], block])
            elif clause in ("NEXT", "RECORD", "VIA"):
                self.expression(tokens, code, self.locals)
            elif clause == "DELIMITED" and tokens.accept("WITH"):
                if tokens.accept("BLANK"):
                    code.append(["CONST", None])
                else:
                    self.file_argument(tokens, code, TRANSFER_CLAUSES, single_name=True)
        if direction not in clauses:
            raise CompileError(tokens.location)
        formats = {"SDF", "DELIMITED"}.intersection(clauses)
        if len(formats) > 1 or (formats and "VIA" in clauses):
            raise CompileError(tokens.location)
        format_name = next(iter(formats), None)
        self.code.append(["CONST", importing])
        self.extend_expression(clauses[direction])
        for clause in ("FIELDS", "FOR", "WHILE", "NEXT", "RECORD", "VIA"):
            self.extend_expression(clauses.get(clause, [["CONST", None]]))
        self.code.append(["CONST", "REST" in clauses])
        if format_name:
            if not any(control.unreachable for control in self.controls):
                self.routine.dependencies.append("SDF" if format_name == "SDF" else "DELIM")
            self.code.append(["CONST", format_name])
            self.extend_expression(clauses.get("DELIMITED") or [["CONST", '"']])
        self.code.extend((["CALL", "_PLYPPER_DB_TRANSFER", 11 if format_name else 9], ["POP"]))

    def sort_statement(self, tokens):
        scope_names = {"FOR", "WHILE", "NEXT", "RECORD", "REST", "ALL"}
        filename = []
        name_first = tokens.accept("TO")
        if name_first:
            self.file_argument(tokens, filename, stop={"ON"}, single_name=True)
        tokens.expect("ON")
        fields = []
        while True:
            name = tokens.take("name")
            flags = tokens.take("name") if tokens.accept("/") else ""
            if flags not in ("", "A", "D", "C", "AC", "DC"):
                raise CompileError(tokens.location)
            fields.append([name, flags])
            if not tokens.accept(","):
                break
        if not name_first:
            tokens.expect("TO")
            self.file_argument(tokens, filename, stop=scope_names, single_name=True)
        scope = self.record_scope(tokens, scope_names)
        self.extend_expression(filename)
        self.code.append(["CONST", fields])
        self.emit_record_scope(scope)
        self.code.extend((["CALL", "_PLYPPER_DB_SORT", 7], ["POP"]))

    def delete_tags(self, tokens):
        while True:
            self.file_argument(tokens, self.code, stop={"IN", ","}, single_name=True)
            if tokens.accept("IN"):
                self.file_argument(tokens, self.code, stop={","}, single_name=True)
            else:
                self.code.append(["CONST", None])
            self.code.extend((["CALL", "ORDDESTROY", 2], ["POP"]))
            if not tokens.accept(","):
                return

    def total_statement(self, tokens):
        scope_names = {"FOR", "WHILE", "NEXT", "RECORD", "REST", "ALL"}
        filename, key, fields = [], [], []
        while tokens.peek().value in ("TO", "ON", "FIELDS"):
            clause = tokens.take()
            if clause == "TO" and not filename:
                self.file_argument(tokens, filename, stop=scope_names | {"ON", "FIELDS"}, single_name=True)
            elif clause == "ON" and not key:
                self.expression(tokens, key, self.locals)
            elif clause == "FIELDS" and not fields:
                fields = [tokens.take("name")]
                while tokens.accept(","):
                    fields.append(tokens.take("name"))
            else:
                raise CompileError(tokens.location)
        if not filename or not key:
            raise CompileError(tokens.location)
        scope = self.record_scope(tokens, scope_names)
        self.extend_expression(filename)
        self.code.extend((["CLOSURE", [], [*key, ["RETURN"]]], ["CONST", fields]))
        self.emit_record_scope(scope)
        self.code.extend((["CALL", "_PLYPPER_DBTOTAL", 8], ["POP"]))

    def join_statement(self, tokens):
        tokens.expect("WITH")
        self.file_argument(tokens, self.code, stop={"TO"}, single_name=True)
        tokens.expect("TO")
        self.file_argument(tokens, self.code, stop={"FIELDS", "FOR"}, single_name=True)
        fields, condition = [], []
        while tokens.peek().value in ("FIELDS", "FOR"):
            if tokens.accept("FIELDS") and not fields:
                while True:
                    name = tokens.take("name")
                    fields.append([name, tokens.take("name")] if tokens.accept("->") else [None, name])
                    if not tokens.accept(","):
                        break
            elif tokens.accept("FOR") and not condition:
                self.expression(tokens, condition, self.locals)
            else:
                raise CompileError(tokens.location)
        self.code.append(["CONST", fields])
        self.code.append(["CLOSURE", [], [*condition, ["RETURN"]]] if condition else ["CONST", None])
        self.code.extend((["CALL", "_PLYPPER_DBJOIN", 4], ["POP"]))

    def update_statement(self, tokens):
        tokens.expect("FROM")
        self.file_argument(tokens, self.code, stop={"ON"}, single_name=True)
        tokens.expect("ON")
        key = []
        self.expression(tokens, key, self.locals)
        random = tokens.accept("RANDOM")
        tokens.expect("REPLACE")
        action = []
        self.replace_fields(tokens, action)
        if not random:
            random = tokens.accept("RANDOM")
        self.code.extend((["CLOSURE", [], [*key, ["RETURN"]]], ["CONST", random],
                          ["CLOSURE", [], [*action, ["CONST", None], ["RETURN"]]],
                          ["CALL", "_PLYPPER_DBUPDATE", 4], ["POP"]))

    def record_scope(self, tokens, names, *, until=()):
        clauses = {}
        while tokens.peek().kind != "end" and tokens.peek().value not in until:
            clause = tokens.take("name")
            if (clause not in names or clause in clauses
                    or (clause in TRANSFER_SCOPES and TRANSFER_SCOPES.intersection(clauses))):
                raise CompileError(tokens.location)
            code = clauses[clause] = []
            if clause in ("FOR", "WHILE"):
                block = []
                self.expression(tokens, block, self.locals)
                code.append(["CLOSURE", [], [*block, ["RETURN"]]])
            elif clause in ("NEXT", "RECORD"):
                self.expression(tokens, code, self.locals)
        return clauses

    def emit_record_scope(self, scope):
        for clause in ("FOR", "WHILE", "NEXT", "RECORD"):
            self.extend_expression(scope.get(clause, [["CONST", None]]))
        self.code.append(["CONST", "REST" in scope])

    def scoped_action(self, tokens, action):
        scope = self.record_scope(tokens, RECORD_CLAUSES)
        self.code.append(["CLOSURE", [], [*action, ["CONST", None], ["RETURN"]]])
        self.emit_record_scope(scope)
        self.code.extend((["CALL", "DBEVAL", 6], ["POP"]))

    def aggregate_statement(self, tokens, mode):
        early_scope = self.record_scope(tokens, RECORD_CLAUSES, until={"TO"}) if mode == "COUNT" else {}
        expressions = 0
        if mode != "COUNT":
            while True:
                block = []
                self.expression(tokens, block, self.locals)
                self.code.append(["CLOSURE", [], [*block, ["RETURN"]]])
                expressions += 1
                if not tokens.accept(","):
                    break
        self.code.append(["ARRAY", expressions])
        tokens.expect("TO")
        variables = 0
        while True:
            target = []
            self.operand(tokens, target, self.locals)
            self.extend_expression(self.reference_code(target, 0, tokens.location))
            variables += 1
            if not tokens.accept(","):
                break
        if variables != (expressions or 1):
            raise CompileError(tokens.location, "Number of output variables does not match the expressions")
        scope = self.record_scope(tokens, RECORD_CLAUSES)
        if early_scope.keys() & scope.keys() or (TRANSFER_SCOPES & early_scope.keys() and TRANSFER_SCOPES & scope.keys()):
            raise CompileError(tokens.location)
        self.code.extend((["ARRAY", variables], ["CONST", mode]))
        self.emit_record_scope(early_scope | scope)
        self.code.extend((["CALL", "_PLYPPER_DB_AGGREGATE", 8], ["POP"]))

    def use_statement(self, tokens, *, tools=False):
        if tokens.peek().kind == "end":
            self.code.extend((["CALL", "DBCLOSEAREA", 0], ["POP"]))
            return
        filename, driver, alias, indexes = [], [["CONST", None]], [["CONST", None]], []
        self.file_argument(tokens, filename, USE_OPTIONS)
        new = read_only = False
        shared = None
        count = 0
        while tokens.peek().kind != "end":
            option = tokens.take("name")
            if option == "VIA":
                driver = []
                self.expression(tokens, driver, self.locals)
            elif option == "ALIAS":
                alias = []
                self.file_argument(tokens, alias, USE_OPTIONS)
            elif option == "NEW":
                new = True
            elif option in ("SHARED", "EXCLUSIVE"):
                shared = option == "SHARED"
            elif option == "READONLY":
                read_only = True
            elif option == "INDEX":
                while True:
                    self.file_argument(tokens, indexes, USE_OPTIONS | {","})
                    count += 1
                    if not tokens.accept(","):
                        break
            else:
                raise CompileError(tokens.location)
        read_mode = ["CALL", "CSETRDONLY", 0] if tools and not read_only else ["CONST", read_only]
        self.code.extend((
            ["CONST", new], *driver, *filename, *alias, ["CONST", shared], read_mode,
            ["CALL", "DBUSEAREA", 6], ["POP"],
        ))
        if indexes:
            self.code.extend((*indexes, ["CALL", "_PLYPPER_SET_INDEXES", count], ["POP"]))

    def replace_fields(self, tokens, code=None):
        if code is None:
            code = self.code
        while True:
            dynamic = tokens.accept("&")
            if dynamic:
                self.macro_source(tokens, code, self.locals)
                code.append(["CALL", "FIELDPOS", 1])
            else:
                name = tokens.take("name")
                alias = None
                if tokens.accept("->"):
                    alias, name = name, tokens.take("name")
            tokens.expect("WITH")
            self.expression(tokens, code, self.locals)
            if dynamic:
                code.append(["CALL", "FIELDPUT", 2])
            else:
                code.extend((["REF_FIELD", alias, name], ["ASSIGN_REFERENCE"]))
            code.append(["POP"])
            if not tokens.accept(","):
                return

    def index_expression(self, tokens):
        start = tokens.offset
        block = []
        self.expression(tokens, block, self.locals)
        expression = self.source_text(tokens.items[start:tokens.offset])
        block.append(["RETURN"])
        return expression, block

    @staticmethod
    def source_text(items):
        text = spell(items[0])
        for left, right in zip(items, items[1:]):
            if right.column != left.column + len(spell(left)):
                text += " "
            text += spell(right)
        return text

    def run_statement(self, tokens):
        if tokens.peek().value == "(":
            self.expression(tokens, self.code, self.locals)
        else:
            command = self.source_text(tokens.items[tokens.offset:])
            tokens.offset = len(tokens.items)
            self.code.append(["CONST", command])
        self.code.extend((["CALL", "_PLYPPER_RUN", 1], ["POP"]))

    def index_statement(self, tokens):
        tokens.expect("ON")
        expression, block = self.index_expression(tokens)
        cdx = tokens.accept("TAG")
        if not cdx:
            tokens.expect("TO")
        flags = {"UNIQUE", "ASCENDING", "DESCENDING", "EVAL", "EVERY", "NOOPTIMIZE", "FOR"}
        if cdx:
            flags.add("TO")
        self.file_argument(tokens, self.code, flags)
        bag = [["CONST", None]]
        condition = [["CONST", ""], ["CONST", None]]
        progress, every = [["CONST", None]], [["CONST", None]]
        options = set()
        while tokens.peek().kind != "end":
            option = tokens.take("name")
            if option not in flags or option in options:
                raise CompileError(tokens.location)
            options.add(option)
            if option == "TO":
                bag = []
                self.file_argument(tokens, bag, flags)
            elif option == "FOR":
                expr, predicate = self.index_expression(tokens)
                condition = [["CONST", expr], ["CLOSURE", [], predicate]]
            elif option == "EVAL":
                _, callback = self.index_expression(tokens)
                progress = [["CLOSURE", [], callback]]
            elif option == "EVERY":
                every = []
                self.expression(tokens, every, self.locals)
        self.code.extend((["CONST", expression], ["CLOSURE", [], block], ["CONST", True if "UNIQUE" in options else None],
                          ["CONST", "DESCENDING" in options]))
        if cdx:
            self.extend_expression(bag)
            self.code.extend(condition)
        self.code.extend(progress)
        self.extend_expression(every)
        if not cdx and "FOR" in options:
            self.extend_expression(condition)
        count = 10 if cdx else 9 if "FOR" in options else 7
        self.code.extend((["CALL", "_PLYPPER_CREATE_TAG" if cdx else "DBCREATEINDEX", count], ["POP"]))

    def reindex_statement(self, tokens):
        clauses = self.get_clauses(tokens, ("EVAL", "EVERY"))
        tokens.accept("NOOPTIMIZE")
        if "EVAL" in clauses:
            self.code.append(["CLOSURE", [], [*clauses["EVAL"], ["RETURN"]]])
        else:
            self.code.append(["CONST", None])
        self.extend_expression(clauses.get("EVERY", [["CONST", None]]))
        self.code.extend((["CALL", "DBREINDEX", 2], ["POP"]))

    def screen_statement(self, tokens):
        self.expression(tokens, self.code, self.locals)
        tokens.expect(",")
        self.expression(tokens, self.code, self.locals)
        if tokens.accept(","):
            self.listbox_statement(tokens)
            return
        if tokens.peek().kind == "end":
            self.code.extend((["CALL", "SETPOS", 2], ["POP"]))
            return
        if tokens.accept("PROMPT"):
            self.expression(tokens, self.code, self.locals)
            message = tokens.accept("MESSAGE")
            if message:
                block = []
                self.expression(tokens, block, self.locals)
                self.code.append(["CLOSURE", [], [*block, ["RETURN"]]])
            self.code.append(["SCREEN_PROMPT", message])
            return
        if tokens.accept("SAY"):
            self.expression(tokens, self.code, self.locals)
            clauses = self.get_clauses(tokens, ("PICTURE", "COLOR"))
            if "PICTURE" in clauses:
                self.code.extend((*clauses["PICTURE"], ["CALL", "TRANSFORM", 2]))
            colored = "COLOR" in clauses
            self.code.extend(clauses.get("COLOR", ()))
            has_get = tokens.accept("GET")
            self.code.append(["SCREEN_SAY", has_get, colored])
            if not has_get:
                return
        else:
            tokens.expect("GET")

        self.warn_getlist(tokens.location, reads=1 if self.dio_dialect else 4)
        binding_name = self.get_binding(tokens)
        if tokens.peek().value in ("CHECKBOX", "PUSHBUTTON"):
            kind = tokens.take()
            self.gui_get(tokens, kind, binding_name, 2)
            return
        clauses = self.get_clauses(tokens, ("PICTURE", "VALID", "WHEN", "COLOR", "RANGE"))
        if self.dio_dialect:
            self.warn_getlist(tokens.location, reads=1)
        for clause in ("PICTURE", "VALID", "WHEN"):
            self.code.extend(clauses.get(clause, [["CONST", None]]))
        instruction = ["MAKE_BOUND_GET", binding_name]
        if "COLOR" in clauses:
            self.code.extend(clauses["COLOR"])
            instruction.append(True)
        self.code.append(instruction)

    def get_binding(self, tokens):
        binding_start = len(self.code)
        binding_offset = tokens.offset
        name = tokens.peek().value
        following = tokens.items[tokens.offset + 1].value if tokens.offset + 1 < len(tokens.items) else ""
        simple_memvar = (tokens.peek().kind == "name" and name not in self.locals and name not in self.fields
                         and name not in self.module_statics
                         and name not in self.declared_memvars and following not in ("[", ":", "->", "("))
        if simple_memvar:
            self.code.append(["REF_ASSIGN_NAME", tokens.take()])
        else:
            self.operand(tokens, self.code, self.locals)
            self.code[binding_start:] = self.reference_code(self.code, binding_start, tokens.location)
        return "".join(spell(token) for token in tokens.items[binding_offset:tokens.offset])

    def get_clauses(self, tokens, allowed):
        clauses = {}
        while tokens.peek().kind == "name":
            word = tokens.peek().value
            matches = [clause for clause in allowed if word == clause or (len(word) >= 4 and clause.startswith(word))]
            if len(matches) != 1:
                break
            kind = matches[0]
            tokens.take()
            if kind in clauses or (kind == "RANGE" and "VALID" in clauses):
                raise CompileError(tokens.location)
            body = []
            self.expression(tokens, body, self.locals)
            if kind == "RANGE":
                tokens.expect(",")
                self.expression(tokens, body, self.locals)
                check = [["GET_LOCAL", "<GET>"], ["CONST", None], *body, ["CALL", "RANGECHECK", 4], ["RETURN"]]
                clauses["VALID"] = [["CLOSURE", ["<GET>"], check]]
                continue
            if kind in ("VALID", "WHEN"):
                body = [["CLOSURE", [], [*body, ["RETURN"]]]]
            clauses[kind] = body
        return clauses

    def listbox_statement(self, tokens):
        self.expression(tokens, self.code, self.locals)
        tokens.expect(",")
        self.expression(tokens, self.code, self.locals)
        tokens.expect("GET")
        self.warn_getlist(tokens.location, reads=3)
        binding_name = self.get_binding(tokens)
        if tokens.peek().value in ("RADIOGROUP", "TBROWSE"):
            kind = tokens.take()
            self.gui_get(tokens, kind, binding_name, 4)
            return
        tokens.expect("LISTBOX")
        self.expression(tokens, self.code, self.locals)
        allowed = ("VALID", "WHEN", "CAPTION", "COLOR")
        clauses = self.get_clauses(tokens, allowed)
        for clause in allowed:
            self.code.extend(clauses.get(clause, [["CONST", None]]))
        self.code.append(["MAKE_LISTBOX_GET", binding_name])

    def gui_get(self, tokens, kind, name, coordinates):
        if coordinates == 4:
            self.expression(tokens, self.code, self.locals)
        else:
            self.code.append(["CONST", None])
        clauses = self.get_clauses(tokens, ("CAPTION", "COLOR", "WHEN", "VALID", "FOCUS", "STATE", "STYLE", "MESSAGE"))
        for value in clauses.values():
            self.extend_expression(value)
        self.code.append(["MAKE_GUI_GET", kind, name, coordinates, list(clauses)])

    def menu_statement(self, tokens):
        name = tokens.peek().value
        if name in self.locals or name in self.module_statics:
            self.reference(tokens, self.code, self.locals)
        else:
            name = tokens.take("name")
            if name in self.fields:
                self.code.append(["REF_FIELD", self.fields[name], name])
            else:
                if name not in self.declared_memvars:
                    self.warn(tokens.location, "C1003", f"Ambiguous reference: '{name}'")
                    for _ in range(2):
                        self.warn(tokens.location, "C1004", f"Ambiguous reference, assuming memvar: '{name}'")
                self.code.append(["REF_ASSIGN_MEMVAR", name])
        self.code.append(["SCREEN_MENU"])

    def warn_getlist(self, location, *, reads, cleared=False):
        if "GETLIST" in self.locals or "GETLIST" in self.declared_memvars:
            return
        for _ in range(reads):
            self.warn(location, "C1003", "Ambiguous reference: 'GETLIST'")
        if cleared:
            self.warn(location, "C1004", "Ambiguous reference, assuming memvar: 'GETLIST'")

    def control_statement(self, tokens):
        keyword = tokens.take()
        if keyword == "WHILE" or (keyword == "DO" and tokens.accept("WHILE")):
            control = Control("WHILE", tokens.location, len(self.code))
            self.controls.append(control)
            self.condition(control, tokens)
        elif keyword == "DO":
            if tokens.accept("CASE"):
                self.controls.append(Control("CASE", tokens.location, len(self.code)))
            else:
                dynamic = tokens.accept("&")
                if dynamic:
                    self.macro_source(tokens, self.code, self.locals)
                else:
                    name = tokens.take("name")
                count = self.do_arguments(tokens) if tokens.accept("WITH") else 0
                self.code.extend((["CALL_DYNAMIC", count] if dynamic else ["CALL", name, count], ["POP"]))
        elif keyword == "IF":
            control = Control("IF", tokens.location, len(self.code))
            self.controls.append(control)
            self.condition(control, tokens)
        elif keyword == "FOR":
            self.for_statement(tokens)
        elif keyword in ("LOOP", "EXIT"):
            for loop in reversed(self.controls):
                if loop.kind in ("WHILE", "FOR"):
                    break
                if loop.kind == "SEQUENCE" and not loop.alternate:
                    number = "C2013" if keyword == "EXIT" else "C2014"
                    raise CompileError(tokens.location, f"{keyword} statement violates enclosing SEQUENCE", number)
            else:
                loop = None
            if loop is None:
                raise CompileError(tokens.location)
            jumps = loop.exits if keyword == "EXIT" else loop.continues
            jumps.append(self.jump("JUMP"))
        else:
            expected = {"ELSE": "IF", "ELSEIF": "IF", "ENDIF": "IF", "ENDDO": "WHILE",
                        "CASE": "CASE", "OTHERWISE": "CASE", "ENDCASE": "CASE", "NEXT": "FOR"}
            if not self.controls or (keyword != "END" and self.controls[-1].kind != expected[keyword]):
                raise CompileError(tokens.location)
            control = self.controls[-1]
            if keyword in ("CASE", "OTHERWISE", "ELSEIF", "ELSE"):
                if control.alternate:
                    raise CompileError(tokens.location)
                if control.branch is not None:
                    control.exits.append(self.jump("JUMP"))
                    self.patch(control.branch)
                    control.branch = None
                if keyword in ("CASE", "ELSEIF"):
                    self.condition(control, tokens)
                else:
                    control.alternate = True
                    control.unreachable = control.constant_branch_taken
            else:
                self.controls.pop()
                if control.kind == "WHILE":
                    for jump in control.continues:
                        self.code[jump][1] = control.start
                    self.code.append(["JUMP", control.start])
                elif control.kind == "FOR":
                    self.finish_for(control, tokens)
                if control.branch is not None:
                    self.patch(control.branch)
                for jump in control.exits:
                    self.patch(jump)

    def jump(self, opcode):
        position = len(self.code)
        self.code.append([opcode, None])
        return position

    def do_arguments(self, tokens):
        count = 0
        while True:
            after = tokens.offset + 1
            bare_name = (tokens.peek().kind == "name"
                         and tokens.peek().value != "NIL" and tokens.peek().value not in self.fields
                         and (after == len(tokens.items) or tokens.items[after].value == ","))
            if bare_name:
                self.reference(tokens, self.code, self.locals, allow_field=True)
            elif tokens.accept("@"):
                self.reference(tokens, self.code, self.locals)
            elif tokens.peek().value == "," or tokens.peek().kind == "end":
                self.code.append(["CONST", None])
            else:
                self.expression(tokens, self.code, self.locals)
            count += 1
            if not tokens.accept(","):
                return count

    def patch(self, position):
        self.code[position][1] = len(self.code)

    def condition(self, control, tokens):
        start = len(self.code)
        self.routine.locations[start] = tokens.location
        self.expression(tokens, self.code, self.locals)
        # CA-Clipper omits driver linker references in literal dead branches.
        opcode, *operands = self.code[start]
        literal = operands[0] if len(self.code) == start + 1 and opcode == "CONST" else None
        control.unreachable = control.constant_branch_taken or literal is False
        control.constant_branch_taken |= literal is True
        control.branch = self.jump("JUMP_FALSE")

    def for_statement(self, tokens):
        name = tokens.take("name")
        if not tokens.accept(":="):
            tokens.expect("=")
        self.expression(tokens, self.code, self.locals)
        self.store(name, tokens.location)
        tokens.expect("TO")
        control = Control("FOR", tokens.location, len(self.code), counter=name)
        self.expression(tokens, control.limit, self.locals)
        if tokens.accept("STEP"):
            self.expression(tokens, control.step, self.locals)
        else:
            control.step.append(["CONST", 1])
        self.load(name, tokens.location, self.code, self.locals)
        self.extend_expression(control.limit)
        self.extend_expression(control.step)
        self.code.append(["FOR_TEST"])
        control.branch = self.jump("JUMP_FALSE")
        self.controls.append(control)

    def finish_for(self, control, tokens):
        if tokens.peek().kind != "end" and tokens.take("name") != control.counter:
            raise CompileError(tokens.location)
        for jump in control.continues:
            self.patch(jump)
        self.load(control.counter, tokens.location, self.code, self.locals)
        self.extend_expression(control.step)
        self.code.append(["ADD"])
        self.store(control.counter, tokens.location)
        self.code.append(["JUMP", control.start])

    def extend_expression(self, instructions):
        self.code.extend(self.relocate(instructions, len(self.code)))

    @staticmethod
    def relocate(instructions, delta):
        for opcode, *operands in instructions:
            if opcode in ("JUMP", "JUMP_TRUE", "JUMP_FALSE"):
                operands[0] += delta
            yield [opcode, *operands]

    def declaration(self, kind, tokens):
        location = tokens.location
        if self.executable_statement and kind not in ("PRIVATE", "PUBLIC"):
            code = "C2052" if kind == "MEMVAR" else "R2001"
            raise CompileError(location, f"{kind} declaration follows executable statement", code)
        while True:
            if kind in ("PUBLIC", "PRIVATE") and self.dynamic_name(tokens, self.code, self.locals):
                initialized = tokens.peek().value in ("[", ":=", "=")
                if tokens.accept("["):
                    count = self.arguments(tokens, self.code, self.locals, "]")
                    self.code.append(["CALL", "ARRAY", count])
                elif tokens.accept(":=") or tokens.accept("="):
                    self.expression(tokens, self.code, self.locals)
                else:
                    self.code.append(["CONST", False if kind == "PUBLIC" else None])
                self.code.append(["DECLARE_DYNAMIC", kind, initialized])
                if tokens.accept(","):
                    continue
                break
            name = tokens.take("name")
            if (name in self.locals or name in self.fields
                    or (kind in ("LOCAL", "STATIC") and name in self.declared_memvars)
                    or (kind == "FILE_STATIC" and name in self.module_statics)):
                raise CompileError(location, f"Name conflicts with previous declaration: '{name}'", "C2016")
            if kind == "MEMVAR":
                self.declared_memvars.add(name)
            else:
                if kind in ("LOCAL", "STATIC"):
                    self.locals.add(name)
                if kind == "STATIC":
                    binding = ["STATIC", name, None]
                    self.code.append(binding)
                elif kind == "FILE_STATIC":
                    self.module_statics.add(name)
                    self.code.append(["INIT_FILE_STATIC", name])
                else:
                    self.code.append([kind, name])
                initialized = True
                if tokens.accept("["):
                    dimensions = self.arguments(tokens, self.code, self.locals, "]")
                    if not dimensions:
                        raise CompileError(location)
                    self.code.append(["CALL", "ARRAY", dimensions])
                elif tokens.accept(":=") or tokens.accept("="):
                    self.expression(tokens, self.code, self.locals)
                else:
                    initialized = False
                if initialized:
                    if kind == "PUBLIC":
                        self.code.append(["SET_PUBLIC", name])
                    else:
                        self.store(name, location)
                if kind == "STATIC":
                    binding[2] = len(self.code)
            if not tokens.accept(","):
                break

    def field_declaration(self, tokens):
        if self.executable_statement:
            raise CompileError(tokens.location, "FIELD declaration follows executable statement", "R2001")
        names = [tokens.take("name")]
        while tokens.accept(","):
            names.append(tokens.take("name"))
        alias = tokens.take("name") if tokens.accept("IN") else None
        for name in names:
            if name in self.locals or name in self.fields or name in self.declared_memvars:
                raise CompileError(tokens.location, f"Name conflicts with previous declaration: '{name}'", "C2016")
            self.fields[name] = alias
        tokens.finish()

    def store(self, name, location):
        if name in self.locals:
            self.code.append(["SET_LOCAL", name])
        elif name in self.module_statics:
            self.code.append(["SET_FILE_STATIC", name])
        elif name in self.fields:
            self.code.append(["SET_FIELD", self.fields[name], name])
        else:
            if name not in self.declared_memvars:
                self.warn(location, "C1004", f"Ambiguous reference, assuming memvar: '{name}'")
            self.code.append(["SET_MEMVAR", name])

    def store_statement(self, tokens):
        value = []
        self.expression(tokens, value, self.locals)
        tokens.expect("TO")
        targets = []
        while True:
            target = []
            self.operand(tokens, target, self.locals)
            targets.append(self.reference_code(target, 0, tokens.location))
            if not tokens.accept(","):
                break
        self.extend_expression(value)
        for target in reversed(targets):
            self.extend_expression(target)
            self.code.append(["ASSIGN_REFERENCE"])
        self.code.append(["POP"])

    def text_statement(self, tokens):
        text = tokens.items.pop().value
        printer = False
        target = [["CONST", None]]
        if tokens.accept("TO"):
            printer = tokens.accept("PRINTER")
            if not printer:
                tokens.expect("FILE")
                target = []
                self.file_argument(tokens, target, single_name=True)
        self.code.extend((["CONST", text], ["CONST", printer]))
        self.extend_expression(target)
        self.code.extend((["CALL", "_PLYPPER_TEXT", 3], ["POP"]))

    def memory_statement(self, tokens):
        saving = tokens.take() == "SAVE"
        tokens.expect("TO" if saving else "FROM")
        self.file_argument(tokens, self.code, stop={"ALL", "ADDITIVE"}, single_name=True)
        if saving:
            tokens.accept("ALL")
            exclude = tokens.accept("EXCEPT")
            if exclude or tokens.accept("LIKE"):
                self.file_argument(tokens, self.code, single_name=True)
            else:
                self.code.append(["CONST", "*"])
            hidden = sorted(self.locals | self.module_statics)
            self.code.extend((["CONST", exclude], ["CONST", hidden], ["CALL", "_PLYPPER_SAVE_MEMORY", 4]))
        else:
            self.code.extend((["CONST", tokens.accept("ADDITIVE")], ["CALL", "_PLYPPER_RESTORE_MEMORY", 2]))
        self.code.append(["POP"])

    def input_statement(self, tokens, *, evaluate):
        if tokens.peek().value == "TO":
            self.code.append(["CONST", None])
        else:
            self.expression(tokens, self.code, self.locals)
        tokens.expect("TO")
        self.code.append(["CALL", "_PLYPPER_INPUT" if evaluate else "_PLYPPER_ACCEPT", 1])
        if evaluate:
            self.code.extend((["DUP"], ["CALL", "EMPTY", 1]))
            no_input = self.jump("JUMP_TRUE")
            self.code.append(["MACRO_EVAL"])
        target = []
        self.operand(tokens, target, self.locals)
        self.extend_expression(self.reference_code(target, 0, tokens.location))
        self.code.append(["ASSIGN_REFERENCE"])
        if evaluate:
            self.patch(no_input)
        self.code.append(["POP"])

    def list_statement(self, tokens, *, display):
        expressions = 0
        if tokens.peek().kind != "end" and tokens.peek().value not in RECORD_CLAUSES | {"OFF", "TO"}:
            while True:
                block = []
                self.expression(tokens, block, self.locals)
                self.code.append(["CLOSURE", [], [*block, ["RETURN"]]])
                expressions += 1
                if not tokens.accept(","):
                    break
        self.code.append(["ARRAY", expressions])
        printer, target, off = False, [["CONST", None]], False
        scope = {}
        while tokens.peek().kind != "end":
            if tokens.accept("OFF"):
                off = True
            elif tokens.accept("TO"):
                if tokens.accept("PRINTER"):
                    printer = True
                else:
                    tokens.expect("FILE")
                    target = []
                    self.file_argument(tokens, target, RECORD_CLAUSES | {"OFF", "TO"}, single_name=True)
            else:
                clauses = self.record_scope(tokens, RECORD_CLAUSES, until={"OFF", "TO"})
                if scope.keys() & clauses.keys() or (TRANSFER_SCOPES & scope.keys() and TRANSFER_SCOPES & clauses.keys()):
                    raise CompileError(tokens.location)
                scope.update(clauses)
        if display and not scope:
            scope["NEXT"] = [["CONST", 1]]
        self.code.extend((["CONST", off], ["CONST", printer]))
        self.extend_expression(target)
        self.emit_record_scope(scope)
        self.code.extend((["CALL", "_PLYPPER_DBLIST", 9], ["POP"]))

    def print_form_statement(self, tokens):
        kind = tokens.take()
        tokens.expect("FORM")
        scope_names = {"FOR", "WHILE", "NEXT", "RECORD", "REST", "ALL"}
        flags = {"NOCONSOLE", "SAMPLE"} if kind == "LABEL" else {"NOCONSOLE", "NOEJECT", "SUMMARY", "PLAIN"}
        options = scope_names | flags | {"TO", "HEADING"}
        self.code.append(["CONST", kind])
        self.file_argument(tokens, self.code, stop=options, single_name=True)
        printer, target, heading, active = False, [], [], []
        while tokens.peek().value not in scope_names and tokens.peek().kind != "end":
            option = tokens.take("name")
            if option == "TO":
                if tokens.accept("PRINTER"):
                    printer = True
                else:
                    tokens.expect("FILE")
                    self.file_argument(tokens, target, options, single_name=True)
            elif option == "HEADING" and kind == "REPORT":
                self.expression(tokens, heading, self.locals)
            elif option in flags and option not in active:
                active.append(option)
            else:
                raise CompileError(tokens.location)
        scope = self.record_scope(tokens, scope_names)
        self.code.append(["CONST", printer])
        self.extend_expression(target or [["CONST", None]])
        self.extend_expression(heading or [["CONST", ""]])
        self.code.append(["CONST", active])
        self.emit_record_scope(scope)
        self.code.extend((["CALL", "_PLYPPER_PRINT_FORM", 11], ["POP"]))

    def load(self, name, location, code, lexical):
        if name in lexical:
            code.append(["GET_LOCAL", name])
        elif name in self.module_statics:
            code.append(["GET_FILE_STATIC", name])
        elif name in self.fields:
            code.append(["GET_FIELD", self.fields[name], name])
        elif name in self.declared_memvars:
            code.append(["GET_MEMVAR", name])
        else:
            self.warn(location, "C1003", f"Ambiguous reference: '{name}'")
            code.append(["GET_NAME", name])

    def return_statement(self, tokens):
        if any(control.kind == "SEQUENCE" and not control.alternate for control in self.controls):
            raise CompileError(tokens.location, "RETURN violates enclosing SEQUENCE", "C2086")
        has_value = tokens.peek().kind != "end"
        if has_value:
            if self.kind == "PROCEDURE":
                self.warn(tokens.location, "C1002", "Procedure returns value")
            self.expression(tokens, self.code, self.locals)
        else:
            if self.kind == "FUNCTION":
                self.warn(tokens.location, "C1001", "RETURN statement with no value in function")
            if self.dio_dialect:
                self.code.append(["RETURN_LAST"])
                return
            self.code.append(["CONST", None])
        self.code.append(["RETURN"])

    def expression(self, tokens, code, lexical, minimum=0, *, statement=False):
        start = len(code)
        self.operand(tokens, code, lexical)
        while True:
            token = tokens.peek().value
            if minimum == 0 and (token in ASSIGNMENTS or (statement and token == "=")):
                assignment = ASSIGNMENTS.get(tokens.take())
                self.assignment(tokens, code, lexical, start, assignment)
                return
            if token not in OPERATORS:
                return
            precedence, opcode = OPERATORS[token]
            if precedence < minimum:
                return
            tokens.take()
            statement = False
            if opcode in ("JUMP_TRUE", "JUMP_FALSE"):
                code.append(["DUP"])
                branch = [opcode, None]
                code.extend((branch, ["POP"]))
                self.expression(tokens, code, lexical, precedence + 1)
                branch[1] = len(code)
            else:
                self.expression(tokens, code, lexical, precedence + (opcode != "POWER"))
                code.append([opcode])

    def reference_code(self, code, start, location):
        opcode, *arguments = code[-1]
        if opcode not in REFERENCE_OPCODES:
            raise CompileError(location)
        return [*code[start:-1], [REFERENCE_OPCODES[opcode], *arguments]]

    def assignment(self, tokens, code, lexical, start, operation):
        target = self.reference_code(code, start, tokens.location)
        if operation is None:
            del code[start:]
        self.expression(tokens, code, lexical)
        if operation is not None:
            code.append([operation])
        # Clipper evaluates the target again after computing a compound result.
        code.extend(self.relocate(target, len(code) - start))
        code.append(["ASSIGN_REFERENCE"])

    def update(self, tokens, code, start, token, postfix):
        target = self.reference_code(code, start, tokens.location)
        if postfix:
            code.append(["DUP"])
        code.extend((["CONST", 1], ["ADD" if token == "++" else "SUBTRACT"]))
        code.extend(self.relocate(target, len(code) - start))
        code.append(["ASSIGN_REFERENCE"])
        if postfix:
            code.append(["POP"])

    def operand(self, tokens, code, lexical):
        start = len(code)
        if tokens.peek().value in ("++", "--"):
            operation = tokens.take()
            self.operand(tokens, code, lexical)
            self.update(tokens, code, start, operation, postfix=False)
        elif tokens.accept("-"):
            self.expression(tokens, code, lexical, 7)
            code.append(["NEGATE"])
        elif tokens.accept("+"):
            self.expression(tokens, code, lexical, 7)
            code.append(["CHECK_NUMBER"])
        elif tokens.accept("!") or tokens.accept(".NOT."):
            self.expression(tokens, code, lexical, 3)
            code.append(["NOT"])
        else:
            self.primary(tokens, code, lexical)
            self.members(tokens, code, lexical)
            if tokens.peek().value in ("++", "--"):
                self.update(tokens, code, start, tokens.take(), postfix=True)

    def primary(self, tokens, code, lexical):
        token = tokens.peek()
        if self.method and tokens.accept(":"):
            if tokens.peek().value != ":":
                raise CompileError(tokens.location)
            code.append(["GET_LOCAL", "SELF"])
        elif self.method and tokens.accept("@"):
            tokens.expect(":")
            name = tokens.take("name")
            count = self.arguments(tokens, code, lexical, ")") if tokens.accept("(") else 0
            code.append(["CALL_METHOD", f"@METHOD:{self.method}:{name}", count])
        elif self.dynamic_name(tokens, code, lexical):
            if tokens.accept("("):
                code.append(["CALL_DYNAMIC", self.arguments(tokens, code, lexical, ")")])
            else:
                code.append(["MACRO_EVAL"])
        elif tokens.accept("("):
            self.expression_list(tokens, code, lexical, ")")
            if tokens.accept("->"):
                self.aliased(tokens, code, lexical, None)
        elif tokens.accept("{"):
            if tokens.accept("|"):
                parameters = tokens.names("|")
                block = []
                self.expression_list(tokens, block, lexical | set(parameters), "}")
                block.append(["RETURN"])
                code.append(["CLOSURE", parameters, block])
            else:
                code.append(["ARRAY", self.arguments(tokens, code, lexical, "}")])
        elif token.kind == "decimal":
            code.append(["DECIMAL", tokens.take()])
        elif token.kind in ("integer", "string", "logical") or token.value == "NIL":
            tokens.take()
            if token.kind == "integer":
                constant = int(token.value)
            elif token.kind == "string":
                constant = token.value[1:-1]
            elif token.kind == "logical":
                constant = token.value in (".T.", ".Y.")
            else:
                constant = None
            code.append(["CONST", constant])
        elif token.kind == "name":
            name = tokens.take()
            if tokens.accept("->"):
                self.aliased(tokens, code, lexical, name)
            elif name in ("IIF", "IF") and tokens.accept("("):
                self.inline_if(tokens, code, lexical)
            elif tokens.peek().value == "(":
                self.call(name, tokens, code, lexical)
            else:
                self.load(name, tokens.location, code, lexical)
        else:
            raise CompileError(tokens.location)

    def aliased(self, tokens, code, lexical, alias):
        if tokens.accept("("):
            body = []
            self.expression_list(tokens, body, lexical, ")")
            body.append(["RETURN"])
            code.append(["EVAL_AREA", alias, body])
        elif alias is None:
            field = tokens.take("name")
            code.append(["GET_SELECTED_FIELD", field])
        elif tokens.accept("&"):
            self.macro_source(tokens, code, lexical)
            code.append(["GET_DYNAMIC_FIELD", alias])
        else:
            field = tokens.take("name")
            code.append(["GET_MEMVAR", field] if alias in ("M", "MEMVAR") else ["GET_FIELD", alias, field])

    def expression_list(self, tokens, code, lexical, end):
        while True:
            self.expression(tokens, code, lexical)
            if not tokens.accept(","):
                tokens.expect(end)
                return
            code.append(["POP"])

    def dynamic_name(self, tokens, code, lexical):
        prefix = None
        if not tokens.accept("&"):
            following = tokens.items[tokens.offset + 1:tokens.offset + 2]
            if tokens.peek().kind != "name" or not following or following[0].value != "&":
                return False
            prefix = tokens.take()
            tokens.expect("&")
            code.append(["CONST", prefix])
        self.macro_source(tokens, code, lexical)
        if prefix is not None:
            code.append(["ADD"])
        return True

    def macro_source(self, tokens, code, lexical):
        if tokens.accept("("):
            self.expression(tokens, code, lexical)
            tokens.expect(")")
            return
        name = tokens.take("name")
        self.load(name, tokens.location, code, lexical)
        dot = tokens.peek()
        if tokens.accept("."):
            suffix = tokens.peek()
            if suffix.kind == "name" and suffix.column == dot.column + 1:
                if name in lexical:
                    raise CompileError(tokens.location, f"Macro of declared symbol: '&{name}.{suffix.value}'", "C2081")
                tokens.take()
                code.extend((["CONST", suffix.spelling or suffix.value], ["ADD"]))

    def inline_if(self, tokens, code, lexical):
        self.expression(tokens, code, lexical)
        tokens.expect(",")
        otherwise, end = ["JUMP_FALSE", None], ["JUMP", None]
        code.append(otherwise)
        if tokens.peek().value == ",":
            code.append(["CONST", None])
        else:
            self.expression(tokens, code, lexical)
        tokens.expect(",")
        code.append(end)
        otherwise[1] = len(code)
        if tokens.peek().value == ")":
            code.append(["CONST", None])
        else:
            self.expression(tokens, code, lexical)
        tokens.expect(")")
        end[1] = len(code)

    def members(self, tokens, code, lexical):
        while tokens.peek().value in (":", "["):
            if tokens.accept("["):
                self.expression(tokens, code, lexical)
                code.append(["GET_INDEX"])
                while tokens.accept(","):
                    self.expression(tokens, code, lexical)
                    code.append(["GET_INDEX"])
                tokens.expect("]")
            else:
                tokens.expect(":")
                name = tokens.take("name")
                if tokens.accept("("):
                    code.append(["CALL_MEMBER", name, self.arguments(tokens, code, lexical, ")")])
                else:
                    code.append(["GET_MEMBER", name])

    def call(self, name, tokens, code, lexical):
        tokens.expect("(")
        code.append(["CALL", name, self.arguments(tokens, code, lexical, ")")])

    def arguments(self, tokens, code, lexical, end):
        arguments = 0
        if not tokens.accept(end):
            while True:
                if tokens.peek().value in (end, ","):
                    code.append(["CONST", None])
                elif tokens.accept("@"):
                    self.reference(tokens, code, lexical)
                else:
                    self.expression(tokens, code, lexical)
                arguments += 1
                if not tokens.accept(","):
                    break
            tokens.expect(end)
        return arguments

    def reference(self, tokens, code, lexical, *, allow_field=False):
        name = tokens.take("name")
        if name in lexical:
            code.append(["REF_LOCAL", name])
        elif name in self.module_statics:
            code.append(["REF_FILE_STATIC", name])
        elif name in self.fields:
            raise CompileError(tokens.location)
        else:
            if name not in self.declared_memvars:
                self.warn(tokens.location, "C1003", f"Ambiguous reference: '{name}'")
                if allow_field:
                    code.append(["DO_REF_NAME", name])
                    return
            code.append(["REF_MEMVAR", name])

    def finish(self):
        if self.controls:
            raise CompileError(self.controls[-1].location)
        # A control block can jump past an explicit RETURN at the end.
        self.code.extend([["RETURN_LAST"]] if self.dio_dialect else [["CONST", None], ["RETURN"]])
        return self.routine


class ClassCompiler:
    def __init__(self, tokens, module):
        tokens.expect("CREATE")
        tokens.expect("CLASS")
        self.location = tokens.location
        display_name = tokens.take("name", preserve_case=True)
        self.name = display_name.upper()
        parents = []
        if tokens.accept("INHERIT") or tokens.accept("FROM"):
            parents.append(tokens.take("name"))
            while tokens.accept(","):
                parents.append(tokens.take("name"))
        metaclass = tokens.take("name") if tokens.accept("METACLASS") else None
        static = tokens.accept("STATIC")
        factory = tokens.take("name") if tokens.accept("FUNCTION") else self.name
        tokens.finish()
        self.visibility = "HIDDEN"
        self.fields = {}
        self.methods = {}
        self.class_fields = {}
        self.class_methods = {}
        self.implementations = {}
        self.implemented = set()
        self.open = True
        self.factory = Routine(factory, [], [
            ["MAKE_CLASS", display_name, parents, self.fields, self.methods, self.class_fields, self.class_methods, metaclass],
            ["RETURN"],
        ], module, static)
        self.factory.locations[0] = self.location

    def member(self, tokens):
        if tokens.accept("END"):
            tokens.expect("CLASS")
            self.open = False
        elif tokens.peek().value in ("EXPORT", "VISIBLE", "PROTECTED", "HIDDEN"):
            visibility = tokens.take()
            self.visibility = "EXPORT" if visibility == "VISIBLE" else visibility
            tokens.expect(":")
        else:
            class_member = tokens.accept("CLASS")
            fields, methods = (self.class_fields, self.class_methods) if class_member else (self.fields, self.methods)
            field = tokens.accept("VAR")
            message = not field and tokens.accept("MESSAGE")
            if not field and not message:
                tokens.expect("METHOD")
            names = [tokens.take("name")]
            while tokens.accept(","):
                names.append(tokens.take("name"))
            if len(names) != len(set(names)):
                raise CompileError(tokens.location, "Duplicate class member", "R2002")
            implementation = tokens.take("name") if message and tokens.accept("METHOD") else None
            route = self.route(tokens, field) if (field or message) and implementation is None else None
            readonly = field and (tokens.accept("READONLY") or tokens.accept("RO") or tokens.accept("NOASSIGN"))
            shared = class_member and field and tokens.accept("SHARED")
            constructor = (not class_member and not field and route is None
                           and (tokens.accept("CONSTRUCTOR") or tokens.accept("CTOR")))
            inspector_flag = tokens.accept("INTERNAL" if field else "ACCESS")
            qualified_field = (field and not class_member and route is not None
                               and route[0] == "ancestor" and route[2] is not None)
            if qualified_field and route[1] is not None:
                # The 2.4b CSYMULTI header leaves a renamed qualified instance variable unbound.
                tokens.finish()
                return
            if qualified_field:
                route = None
            if route is not None and (readonly or shared or route[1] is not None and len(names) > 1):
                raise CompileError(tokens.location, "Unsupported clauses for a Class(y) alias", "R2002")
            for name in names:
                if name in fields or name in methods:
                    raise CompileError(tokens.location, f"Duplicate class member: {name}", "R2002")
                if route is not None:
                    kind, target, owner = route
                    if kind == "ancestor" and owner is None and not field and (target in fields or target in methods):
                        kind = "local"
                    methods[name] = self.message_entry([kind, target or name, owner, field],
                                                       inspector_flag != field)
                elif field:
                    if qualified_field:
                        fields[name] = [self.visibility, shared, readonly, inspector_flag, True]
                    elif inspector_flag:
                        fields[name] = [self.visibility, shared, readonly, True]
                    elif readonly:
                        fields[name] = [self.visibility, shared, True]
                    else:
                        fields[name] = [self.visibility, True] if shared else self.visibility
                else:
                    method = implementation or name
                    if implementation == "CSYNAMESTR":
                        target = ["name-string", None, None, False]
                    else:
                        target = self.implementations.setdefault(method, f"@METHOD:{self.name}:{method}")
                    methods[name] = self.message_entry(target, inspector_flag)
                    if constructor:
                        if name in self.class_fields or name in self.class_methods:
                            raise CompileError(tokens.location, f"Duplicate class member: {name}", "R2002")
                        self.class_methods[name] = [["constructor", name, None, False], self.visibility]
        tokens.finish()

    def message_entry(self, target, inspect):
        return [target, self.visibility, True] if inspect else [target, self.visibility]

    @staticmethod
    def route(tokens, field):
        target = tokens.take("name") if tokens.accept("IS") else None
        if tokens.accept("IN"):
            return "ancestor", target, tokens.take("name")
        if tokens.accept("TO"):
            if tokens.accept("CLASS"):
                return "class", target, tokens.take("name")
            return "forward", target, tokens.take("name")
        if target is not None:
            return (target.lower() if not field and target in ("NULL", "DEFERRED") else "ancestor",
                    target, None)
        return None

    def method(self, tokens):
        tokens.expect("METHOD")
        kind = tokens.take() if tokens.peek().value in ("FUNCTION", "PROCEDURE") else "METHOD"
        name = tokens.take("name")
        if name not in self.implementations or name in self.implemented:
            raise CompileError(tokens.location, f"Unexpected method definition: {name}", "R2002")
        parameters = tokens.names(")") if tokens.accept("(") else []
        self.implemented.add(name)
        return kind, self.implementations[name], ["SELF", *parameters], name

    def finish(self):
        missing = self.implementations.keys() - self.implemented
        if self.open or missing:
            message = f"Missing method definitions: {', '.join(sorted(missing))}" if missing else "Missing END CLASS"
            raise CompileError(self.location, message, "R2002")


def compile_module(path, include_dirs, diagnostics, warnings, *, headers=(), short_locals=False, dio_dialect=False):
    current = None
    initializer = None
    routines = []
    module = path.resolve()
    module_statics = set()
    preprocessor = Preprocessor(include_dirs)
    classy = None
    announcement = None
    dependencies = []
    procedure_files = [path.resolve()]

    def sources():
        for source in procedure_files:
            yield from preprocessor.read(source)

    for line in chain(preprocessor.read(STANDARD_HEADER), *(preprocessor.read(h) for h in headers), sources()):
        if short_locals and current and not any(t.value in ("PROCEDURE", "FUNCTION") for t in line.items[:2]):
            names = {name[:10]: name for name in current.locals if len(name) >= 10}
            for index, token in enumerate(line.items):
                if token.kind == "name" and token.value[:10] in names:
                    line.items[index] = replace(token, value=names[token.value[:10]])
        if tuple(token.value for token in line.items[:3]) == ("SET", "PROCEDURE", "TO"):
            line.offset = 3
            if line.peek().kind != "end":
                filename = "".join(spell(item) for item in line.items[3:]).strip("\"'")
                if not Path(filename).suffix:
                    filename += ".PRG"
                source = preprocessor.find_include(filename, line.location).resolve()
                if source not in procedure_files:
                    procedure_files.append(source)
            continue
        if line.peek().value in ("REQUEST", "EXTERNAL") and (current is None or not current.executable_statement):
            line.take()
            while True:
                dependencies.append(line.take("name"))
                if not line.accept(","):
                    break
            line.finish()
            continue
        if current is None and line.accept("ANNOUNCE"):
            name = line.take("name")
            line.finish()
            if announcement is None:
                announcement = name
            continue
        if classy is not None and classy.open:
            classy.member(line)
            continue
        if ("__PLYPPER_CLASSY__" in preprocessor.macros
                and [token.value for token in line.items[:2]] == ["CREATE", "CLASS"]):
            if current is not None:
                routines.append(current.finish())
                current = None
            if classy is not None:
                classy.finish()
            classy = ClassCompiler(line, module)
            routines.append(classy.factory)
            continue
        if classy is not None and line.peek().value == "METHOD":
            if current is not None:
                routines.append(current.finish())
            kind, name, parameters, message = classy.method(line)
            current = RoutineCompiler(kind, name, parameters, module, True, diagnostics, warnings, module_statics)
            current.method = classy.name
            if line.accept(","):
                current.routine.locations[0] = line.location
                target = line.take("name") if line.peek().kind == "name" else message
                line.expect("(")
                count = current.arguments(line, current.code, current.locals, ")")
                current.code.append(["CALL_SUPER", target, count])
            line.finish()
            continue
        routine_offset = int(line.peek().value in ("STATIC", "INIT", "EXIT"))
        if len(line.items) > routine_offset + 1 and line.items[routine_offset + 1].kind == "name":
            keyword = line.items[routine_offset]
            abbreviated = {"PROC": "PROCEDURE", "FUNC": "FUNCTION"}.get(keyword.value)
            if abbreviated is not None:
                line.items[routine_offset] = replace(keyword, value=abbreviated)
        lifecycle = None
        if (len(line.items) >= 2 and line.items[0].value in ("INIT", "EXIT")
                and line.items[1].value == "PROCEDURE"):
            lifecycle = line.take()
        static = (line.peek().value == "STATIC" and len(line.items) >= 2
                  and line.items[1].value in ("PROCEDURE", "FUNCTION"))
        if static:
            line.take()
        elif current is None and line.accept("STATIC"):
            if initializer is None:
                initializer = RoutineCompiler("PROCEDURE", "@FILESTATIC", [], module, True,
                                              diagnostics, warnings, module_statics)
                initializer.routine.initializer = True
            start = len(initializer.code)
            initializer.declaration("FILE_STATIC", line)
            if len(initializer.code) > start:
                initializer.routine.locations[start] = line.location
            line.finish()
            continue
        if line.peek().value in ("PROCEDURE", "FUNCTION"):
            if current is not None:
                routines.append(current.finish())
            kind = line.take()
            name = line.take("name")
            parameters = line.names(")") if line.accept("(") else []
            line.finish()
            current = RoutineCompiler(kind, name, parameters, module, static, diagnostics, warnings, module_statics)
            current.routine.lifecycle = lifecycle
        elif current is not None:
            current.dio_dialect = dio_dialect
            current.statement(line)
        else:
            current = RoutineCompiler("PROCEDURE", path.stem.upper(), [], module, False,
                                      diagnostics, warnings, module_statics)
            current.dio_dialect = dio_dialect
            current.statement(line)
    if current is not None:
        routines.append(current.finish())
    if classy is not None:
        classy.finish()
    if initializer is not None:
        routines.insert(0, initializer.finish())
    if not routines and (announcement or dependencies):
        routines.append(Routine("@MODULE", [], [["CONST", None], ["RETURN"]], module, True, initializer=True))
    if routines:
        routines[0].announcement = announcement
        routines[0].dependencies.extend(dependencies)
        routines[0].classy = "__PLYPPER_CLASSY__" in preprocessor.macros or classy is not None
    return routines


class LinkError(Exception):
    pass


def macro_tokens(text):
    location = Location(Path("<macro>"), 1)
    return Tokens(tokenize(text, location), location)


def compile_macro(text, parameters=()):
    tokens = macro_tokens(text)
    compiler = RoutineCompiler("FUNCTION", "", parameters, tokens.location.path, False, [], False)
    compiler.expression(tokens, compiler.code, compiler.locals)
    tokens.finish()
    compiler.code.append(["RETURN"])
    return compiler.code


def variable_names(code):
    for operation, *operands in code:
        if operation in ("GET_FIELD", "SET_FIELD", "REF_FIELD"):
            yield operands[1]
        elif operation in ("GET_SELECTED_FIELD", "REF_SELECTED_FIELD", "GET_NAME", "DO_REF_NAME", "REF_ASSIGN_NAME",
                           "GET_MEMVAR", "SET_MEMVAR", "REF_MEMVAR", "REF_ASSIGN_MEMVAR", "PRIVATE", "PUBLIC"):
            yield operands[0]
        elif operation in ("CLOSURE", "EVAL_AREA"):
            yield from variable_names(operands[1])


def called_names(code):
    for op, *args in code:
        if op == "CALL":
            yield args[0]
        elif op in ("CLOSURE", "EVAL_AREA"):
            yield from called_names(args[1])
        elif op == "READ_GETS":
            yield "READMODAL"


def linked_code(code, symbols, known, missing, module_id):
    result = []
    for opcode, *operands in code:
        if opcode in ("CALL", "CALL_METHOD"):
            name = operands[0]
            operands[0] = symbols.get(name, name)
            if operands[0] not in known:
                missing.add(name)
        elif opcode == "MAKE_CLASS":
            parents = operands[1]
            operands[1] = [symbols.get(parent, parent) for parent in parents]
            missing.update(parent for parent, target in zip(parents, operands[1]) if target not in known)
            metaclass = operands[6]
            if metaclass is not None:
                operands[6] = symbols.get(metaclass, metaclass)
                if operands[6] not in known:
                    missing.add(metaclass)
            for index in (3, 5):
                operands[index] = {name: [symbols[target] if isinstance(target, str) else target, *properties]
                                   for name, (target, *properties) in operands[index].items()}
        elif opcode in ("CLOSURE", "EVAL_AREA"):
            operands[1] = linked_code(operands[1], symbols, known, missing, module_id)
        elif opcode in FILE_STATIC_OPCODES:
            opcode = FILE_STATIC_OPCODES[opcode]
            operands[0] = f"@static:{module_id}:{operands[0]}"
        result.append([opcode, *operands])
    return result


def link(routines, builtins, *, debug=False, link_names=None):
    entry = next((routine for routine in routines if not routine.initializer and routine.lifecycle is None), None)
    if entry is None:
        raise LinkError("No entry procedure or function")
    definitions = {}
    module_symbols = {}
    module_ids = {}
    initializers = []
    start_procedures = []
    exit_procedures = []
    announcements = set()
    routine_names = []
    for ordinal, routine in enumerate(routines):
        symbols = module_symbols.setdefault(routine.module, {})
        module_ids.setdefault(routine.module, len(module_ids))
        name = f"@{ordinal}:{routine.name}" if routine.static or routine.lifecycle else routine.name
        routine_names.append(name)
        if routine.lifecycle is None:
            if name in definitions or routine.name in symbols:
                raise LinkError(f"Duplicate symbol: {routine.name}")
            symbols[routine.name] = name
        elif routine.lifecycle == "INIT":
            start_procedures.append(name)
        else:
            exit_procedures.append(name)
        if routine.announcement is not None:
            if routine.announcement in announcements:
                raise LinkError(f"Duplicate module identifier: {routine.announcement}")
            announcements.add(routine.announcement)
        definitions[name] = {"parameters": routine.parameters}
        if routine.initializer:
            initializers.append(name)

    known = definitions.keys() | builtins
    rdd_requests = {name for routine in routines for name in routine.dependencies if name in STARTUP_DRIVERS}
    if any("DBFONLY" in chain(routine.dependencies, called_names(routine.code)) for routine in routines):
        rdd_requests.add("DBF")
    dependencies = known | announcements | set(STARTUP_DRIVERS)
    uses_classy = any(routine.classy for routine in routines)
    version = FORMAT_VERSION if uses_classy else 1
    # RCOOP's error log includes Clipper procedure names and source line numbers.
    error_installers = {"ERRORSYS", "REITCOMSYS", "REITCOMSYSTEM", "PROCNAME", "PROCLINE"}
    report_error_lines = any(ins[0] == "CALL" and ins[1] in error_installers
                             for routine in routines for ins in routine.code)
    for routine, name in zip(routines, routine_names):
        symbols = module_symbols[routine.module]
        if link_names:
            symbols = {**link_names, **symbols}
            for target in chain(routine.dependencies, called_names(routine.code)):
                if target[:10] in link_names:
                    symbols.setdefault(target, link_names[target[:10]])
        missing = {dependency for dependency in routine.dependencies
                   if symbols.get(dependency, dependency) not in dependencies}
        definition = definitions[name]
        definition["code"] = linked_code(routine.code, symbols, known, missing, module_ids[routine.module])
        # Keyboard traps and EventError:Create() report the source line of their caller.
        if any((ins[0] == "CALL" and ins[1] in ("INKEY", "INKEYTRAP"))
               or (ins[0] == "CALL_MEMBER" and ins[1] == "CREATE") for ins in routine.code):
            line = 0
            sites = {}
            for pc, instruction in enumerate(routine.code):
                if pc in routine.locations:
                    line = routine.locations[pc].line
                if instruction[0] in ("CALL", "CALL_MEMBER"):
                    sites[str(pc)] = line
            definition["input_lines"] = sites
        if report_error_lines and routine.locations:
            definition["error_lines"] = {pc: loc.line for pc, loc in routine.locations.items()}
        if debug and routine.locations:
            definition["debug"] = {
                "name": routine.name.removeprefix("@METHOD:"),
                "locations": {pc: [str(location.path.resolve()), location.line]
                              for pc, location in routine.locations.items()},
            }
        if missing:
            raise LinkError(f"{routine.name}: unresolved symbols: {', '.join(sorted(missing))}")
    from .basecls import BASECLS_MOUSE_LINKS

    basecls_mouse = any(name in BASECLS_MOUSE_LINKS and name in builtins
                        for routine in routines
                        for name in chain(routine.dependencies, called_names(routine.code))
                        if name not in module_symbols[routine.module])
    variable_symbols = set().union(*(routine.variable_symbols for routine in routines))
    return {
        "format": FORMAT,
        "version": version,
        **({"variable_symbols": sorted(variable_symbols)} if variable_symbols else {}),
        **({"classy": True} if uses_classy else {}),
        "entry": module_symbols[entry.module][entry.name],
        "initializers": initializers,
        "init_procedures": start_procedures[::-1],
        "exit_procedures": exit_procedures,
        **({"basecls_mouse": True} if basecls_mouse else {}),
        **({"rdd_requests": sorted(rdd_requests)} if rdd_requests else {}),
        **({"rdd_default_startup": False} if "RDDSYS" in announcements else {}),
        **({"s87_keys": True} if any("_S87KEYS" in r.dependencies for r in routines) else {}),
        "routines": definitions,
    }
