"""DBX configuration records, their NTX key and text export in RCOOP.LIB."""

from contextlib import contextmanager

from .forms import Get
from .locking import TableLockedError
from .oop_system import argument, draw_edge
from .rcoop_dialogs import assign_reference
from .terminal import color_attribute


ALIAS = "RC_SYS_DB"
KEY = "IndexExpression( VarSection, VarName )"
MEMOS = "INFO INFOGER INFOENG INFOFRA VALUETYPE VALUE FORMAT FORMATMIN FORMATMAX FORMATDEF PREBLOCK POSTBLOCK".split()
SCHEMA = [("VARSECTION", "C", 30, 0), ("VARNAME", "C", 30, 0), ("HIDDEN", "L", 1, 0),
          *((field, "M", 10, 0) for field in MEMOS)]


def filename(vm, suffix):
    return vm.exe_name().rsplit("\\", 1)[-1].rsplit(".", 1)[0].upper() + suffix


def index_key(vm, section, variable):
    parts = []
    for arg in (section, variable):
        part = vm.apply_binary("ADD", argument(arg), " " * 30)[:30]
        if hasattr(arg, "assign"):
            arg.assign(part)
        parts.append(part)
    return ".".join(parts)


def sdb_use(vm, name, alias=None, exclusive=None, seconds=None):
    name = argument(name)
    alias = argument(alias, name)
    exclusive = argument(exclusive, True)
    remaining = argument(seconds, 5)
    wait_forever = remaining == 0
    while wait_forever or remaining > 0:
        try:
            if vm.db_use(True, None, name, alias, exclusive is False, False):
                return True
        except TableLockedError:
            vm.net_error(True)
        vm.inkey(0.5)
        remaining = assign_reference(seconds, remaining - 0.5)
    return False


def sdb_close(vm):
    areas = vm.work_areas
    number = areas.select(ALIAS)
    if not number or number > 250:
        return False
    old = areas.selected
    try:
        areas.select_area(number)
        areas.close_area()
    finally:
        areas.selected = old
    return True


@contextmanager
def config_area(vm, *, restore=True, indexed=True):
    areas = vm.work_areas
    old = areas.selected
    opened = sdb_use(vm, filename(vm, ".DBX"), ALIAS)
    try:
        if opened and indexed:
            vm.db_set_index(filename(vm, ".IDX"))
        yield areas.current if opened else None
    finally:
        if opened:
            sdb_close(vm)
        if restore:
            areas.selected = old


def check_db(vm):
    file = filename(vm, ".DBX")
    if not vm.invoke("FILE", [file]):
        vm.work_areas.create(file, SCHEMA)
    if vm.type_of_expression("_RC_LANGUAGE") == "U":
        from .runtime import Cell
        vm.public["_RC_LANGUAGE"] = Cell("GER")
    idx = filename(vm, ".IDX")
    if not vm.invoke("FILE", [idx]):
        with config_area(vm, restore=False, indexed=False) as db:
            if db is not None:
                db.create_index(idx, KEY)


def reorganize(vm):
    with config_area(vm, restore=False) as db:
        if db is not None:
            db.reindex()


def get(db, name):
    return db.field_get(db.field_pos(name))


def add(vm, variable, value=None, description=None, section=None, picture=None, low=None, high=None, default=None,
        before=None, after=None, german=None, english=None, french=None, language=None, hidden=None):
    variable = assign_reference(variable, vm.alltrim(argument(variable)))
    section = assign_reference(section, vm.alltrim(argument(section, "")))
    value = argument(value)
    translations = [argument(item, "") for item in (german, english, french)]
    lang = assign_reference(language, vm.case_text(argument(language, "GER")[:3].strip(" "), True))
    info = argument(description, "")
    if translations[0].strip(" ") and not info.strip(" ") and lang in ("GER", "ENG", "FRA"):
        info = assign_reference(description, translations[("GER", "ENG", "FRA").index(lang)])

    def convert(item):
        return vm.invoke("CONVERTX2C", [item])

    values = [section, variable, argument(hidden, False), info, *translations, vm.valtype(value), convert(value),
              argument(picture, ""), *(convert(argument(item, "")) for item in (low, high, default)),
              argument(before, "{||(.T.)}"), argument(after, "{||(.T.)}")]
    with config_area(vm) as db:
        if db is None or db.seek(index_key(vm, section, variable), False):
            return False
        db.append()
        for pos, entry in enumerate(values, 1):
            vm.put_field(db, pos, entry)
    return True


def setup_var(vm, variable=None, section=None):
    if not isinstance(argument(variable), str):
        return None
    argument(section, "")
    variable = assign_reference(variable, vm.case_text(vm.alltrim(argument(variable)), True))
    with config_area(vm) as db:
        if db is not None:
            for n in range(1, db.lastrec() + 1):
                db.go_to(n)
                if vm.case_text(vm.alltrim(get(db, "VARNAME")), True) == variable:
                    kind, value = get(db, "VALUETYPE"), str(get(db, "VALUE"))
                    if kind == "C":
                        return value.strip(" ")
                    if kind in ("L", "N", "D"):
                        return vm.invoke({"L": "LOGICAL", "N": "VAL", "D": "CTOD"}[kind], [value])
                    break


def setup_array(vm):
    # The original builds its array locally and returns NIL.
    with config_area(vm, restore=False) as db:
        if db is not None:
            for n in range(1, db.lastrec() + 1):
                db.go_to(n)


def sections(db, hidden):
    tree = {}
    for n in range(1, db.lastrec() + 1):
        db.go_to(n)
        section, name = get(db, "VARSECTION").rstrip(), get(db, "VARNAME").rstrip()
        listing = tree.setdefault(section or "(Unspecified)", {})
        if section and (hidden or not get(db, "HIDDEN")):
            label = ("░" if get(db, "HIDDEN") else "") + name
            listing.setdefault(label, n)
    return {section: dict(sorted(entries.items())) for section, entries in sorted(tree.items())}


def write_ini(vm):
    path = filename(vm, ".INI")
    with config_area(vm, restore=False) as db:
        if db is None:
            return
        lines = ["; Generic Initialization-File", "; Origin: " + filename(vm, ".DBX")]
        types = {"C": "Charakter", "N": "Numeric", "L": "Logic"}
        for section, entries in sections(db, False).items():
            lines.extend(["", "[" + section + "]"])
            for name, pos in entries.items():
                db.go_to(pos)
                lines.extend(["   ; " + get(db, "INFO").strip() + ". ValueType: " + types.get(get(db, "VALUETYPE"), "(unknown)"),
                              "   " + name + "=" + get(db, "VALUE").strip()])
        lines.extend(["", "; EoF: " + path, "", ""])
        vm.set_output_file(19, path)
        vm.alternate_output, vm.console_output = True, False
        try:
            vm.qqout("\r\n".join(lines))
        finally:
            vm.alternate_output, vm.console_output = False, True
            vm.set_output_file(19, "")


def edit_value(vm, db, row, col, color):
    from .runtime import Accessor
    old = str(get(db, "VALUE"))
    kind = get(db, "VALUETYPE")
    if kind == "L":
        value = "YES" if old.strip().upper() == "NO" else "NO"
    elif kind in ("C", "N"):
        # The GET reads a 250-column buffer. Only assignment pads the stored memo.
        value = old

        def write_buffer(text):
            nonlocal value
            value = text[:250].ljust(250)

        cell = Accessor(lambda: value[:250].ljust(250), write_buffer)
        picture = str(get(db, "FORMAT")) or "@S30 " + ("X" if kind == "C" else "9") * 250
        field = Get(row, col, cell, picture, vm.evaluate_macro(str(get(db, "POSTBLOCK"))),
                    vm.evaluate_macro(str(get(db, "PREBLOCK"))), name="CVALUE", assign_on_undo=True)
        # Both DOS libraries report these READMODAL call sites to the active SET KEY.
        field.binding_arguments = ("EDITVALUE", 687 if kind == "C" else 703, "CVALUE")
        field.set("COLORSPEC", color)
        vm.terminal.set_cursor_style(1)
        try:
            vm.read_get_fields([field])
        finally:
            vm.terminal.set_cursor_style(0)
        default = str(get(db, "FORMATDEF"))
        if default and not value.strip(" "):
            value = default
    else:
        return None
    if not db.lock_record():
        vm.invoke("WAITFORKEY", ["Setup-Record could not be saved. Try again, when all users logged out."])
        return None
    try:
        vm.put_field(db, db.field_pos("VALUE"), value)
    finally:
        db.unlock()
    return [value.rstrip(), old.rstrip()] if value != old else None


def edit(vm, color=None, offset=None):
    screen = vm.terminal
    colors = argument(color, screen.set_color()).split(",")
    offset = argument(offset, 0)
    base = colors[0]
    bg = base.partition("/")[2].strip() or "N"
    highlight = bg + "+/" + bg
    editor_color = assign_reference(color, ",".join(colors + [highlight]))
    normal_attr, label_attr = color_attribute(base), color_attribute(highlight)
    active_attr = color_attribute(colors[1]) if len(colors) > 1 and colors[1] else label_attr
    row = int((screen.row_count - 17) / 2) + int(offset)
    col = int((screen.column_count - 73) / 2)
    lang = vm.find_memvar("_RC_LANGUAGE")
    lang = lang.value.strip().upper()[:3] if lang and isinstance(lang.value, str) else ""
    german = lang == "GER"
    bounds = (row - 1, col, row + 17, col + 73)
    saved = screen.save(*bounds)
    changes = []
    with config_area(vm) as db:
        if db is None:
            return changes
        supervisor = vm.find_memvar("_SUPERVISOR")
        tree = {section: entries for section, entries in sections(db, bool(supervisor and supervisor.value)).items()
                if entries}
        if not tree:
            return changes
        vm.invoke("COLORWIN", [row, col + 2, row + 17, col + 73, "N+/N"])
        screen.box_rectangle(row - 1, col, row + 16, col + 72, " " * 8, " ", normal_attr)
        title = "Ändern der System-Variablen" if german else "Edit System Database"
        screen.write(row - 1, col, vm.center(title, 73, True), active_attr)
        for top, left, bottom, right in ((0, 0, 16, 72), (10, 37, 12, 70), (13, 2, 15, 70)):
            draw_edge(vm, row + top, col + left, row + bottom, col + right, base)
        index = [0, 0]
        focus = 0
        try:
            while True:
                sects = list(tree)
                section = sects[index[0]]
                variables = list(tree[section])
                index[1] = min(index[1], len(variables) - 1)
                name = variables[index[1]]
                db.go_to(tree[section][name])
                for pane, (choices, left, height, title) in enumerate((
                        (sects, col + 4, 10, "Sektionen" if german else "Sections"),
                        (variables, col + 39, 7, "Variablen" if german else "Variables"))):
                    draw_edge(vm, row + 1, left - 2, row + height + 2, left + 31, base, pane == focus)
                    screen.write(row + 1, left, title, label_attr)
                    first = max(0, index[pane] - height + 1)
                    for i in range(height):
                        label = choices[first + i] if first + i < len(choices) else ""
                        attr = active_attr if pane == focus and first + i == index[pane] else normal_attr
                        screen.write(row + 2 + i, left, label[:30].ljust(30), attr)
                description = get(db, "INFO")
                if lang in ("GER", "ENG", "FRA"):
                    description = get(db, "INFO" + lang) or description
                info = description if focus else ("Sektion: " if german else "Section: ") + section
                screen.write(row + 14, col + 4, vm.center(info, 65, True), normal_attr if focus else label_attr)
                value = str(get(db, "VALUE")).strip() if focus else ""
                value = value[:26] + " ..." if len(value) > 30 else value.ljust(30)
                screen.write(row + 11, col + 39, value, normal_attr if focus else label_attr)
                if focus and get(db, "VALUETYPE") == "L":
                    hint = "(Return zum Umschalten) " if german else "(Press Return to toggle)"
                    screen.write(row + 11, col + 44, hint, label_attr)
                key = vm.inkey(0)
                if key == 27:
                    break
                if key == 9 or (key == 13 and focus == 0):
                    focus = 1 - focus
                elif key == 13:
                    draw_edge(vm, row + 10, col + 37, row + 12, col + 70, base, True)
                    pair = edit_value(vm, db, row + 11, col + 39, editor_color)
                    draw_edge(vm, row + 10, col + 37, row + 12, col + 70, base)
                    if pair:
                        changes.append([section + ":" + name.lstrip("░"), *pair])
                else:
                    count = len(variables if focus else sects)
                    delta = {24: 1, 5: -1, 3: 7 if focus else 10, 18: -7 if focus else -10,
                             31: count, 30: -count}.get(key, 0)
                    index[focus] = min(max(0, index[focus] + delta), count - 1)
        finally:
            screen.restore_screen(*bounds, saved)
    return changes


CONFIG_FUNCTIONS = {
    "SYSDBNAME": lambda vm: filename(vm, ".DBX"), "SYSNTXNAME": lambda vm: filename(vm, ".IDX"),
    "SETUPVAR": setup_var, "SETUPARRAY": setup_array, "SDBUSE": sdb_use, "SDBCLOSE": sdb_close,
    "SYSDBREORG": reorganize, "CHECKSYSDB": check_db, "INDEXEXPRESSION": index_key, "ADD2SYSDB": add,
    "EDITSYSDB": edit, "WRITEASINI": write_ini,
}
