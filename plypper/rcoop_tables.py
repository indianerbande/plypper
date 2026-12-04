"""Public system tables, users and access levels from the RCOOP installation."""

from .memo import character_value
from .oop_system import argument
from .rcoop_dialogs import assign_reference
from .rcoop_profile import assign, create, normalized, read_form, widget


def mem(vm, name):
    cell = vm.find_memvar(name.upper())
    if cell is None:
        return vm.signal_error(name.upper()[:10], 1003, description="Variable does not exist", gencode=12)
    return cell.value


def init_system(vm, *_):
    from .runtime import Cell

    vm.invoke("ERRORSYS", [])
    defaults = (
        ("_RCS_COLOR", lambda: vm.get_member(vm.invoke("COLORSET", []), "DEFAULT", [])),
        ("_RCS_SYSTAB", lambda: vm.invoke("SYSTABLE", [])),
        ("_RCS_SUPERVISOR", lambda: False),
        ("_RCS_LANGUAGE", lambda: "GER"),
    )
    for name, factory in defaults:
        current = vm.find_memvar(name)
        if current is None or current.value is None:
            vm.public[name] = Cell(factory())


def find_path(vm, path=None, *_):
    if vm.invoke("EMPTY", [path]):
        return ""
    if vm.invoke("DIRECTORY", [path, "D"]) or vm.invoke("DIRMAKE", [path]) == 0:
        return path
    return ""


SYSTEM_TABLES = ("User", "Events", "Printer", "Registry", "Help", "Colors", "Equation")


def table_init(vm, obj, command=None, path=None, *_):
    command = assign_reference(command, normalized(vm, argument(command, "")).strip(" "))
    path_ref = path
    path = find_path(vm, argument(path, ""))
    if path and not path.endswith("\\"):
        path += "\\"
    assign_reference(path_ref, path)
    assign(obj, PATH=path, DATABASES=[])
    for alias in SYSTEM_TABLES:
        if alias.upper() in command:
            name = path + alias
            table = create(vm, "TABLE", "Sys#" + alias, name, alias)
            vm.member_reference(table, "CREATIONSTR", None).value = (
                "{ || SysTabCrt( '" + alias.upper() + "','" + name + "' ) }"
            )
            vm.get_member(table, "CHECK", [True])
            obj.values["DATABASES"].append(table)
    return obj


def table_info(vm, obj, *_):
    tables = obj.values["DATABASES"]
    if not vm.len(tables):
        vm.invoke("WAITFORKEY", ["Es gibt keine Systemdatenbanken"])
    else:
        text = f"Systemdatenbanken| |Pfad: {obj.values['PATH']}| |Datenbank            Filename     Alias    OK|"
        text += "─" * 20 + " " + "─" * 12 + " " + "─" * 8 + " ──|"
        for table in tables:
            path = vm.get_member(table, "FILENAME").split("\\")[-1]
            text += (
                f"{vm.get_member(table, 'TABLENAME')[:20]:20} {path[:12]:12} "
                f"{vm.get_member(table, 'ALIASNAME')[:8]:8} {'√' if vm.get_member(table, 'EXISTING') else ' '}|"
            )
        vm.invoke("NACHFRAGE", ["Info", text, [" OK "]])
    return obj


def set_system(vm, command=None, path=None, *_):
    init_system(vm)
    vm.get_member(mem(vm, "_RCS_SYSTAB"), "INITIALIZE", [command, "SYSTEM" if path is None else path])


def info_system(vm, *_):
    init_system(vm)
    vm.get_member(mem(vm, "_RCS_SYSTAB"), "INFO", [])


def get_table(vm, name=None, *_):
    if not vm.invoke("EMPTY", [name]):
        tables = vm.get_member(mem(vm, "_RCS_SYSTAB"), "DATABASES")
        for i in range(vm.len(tables)):
            table = tables[i]
            if normalized(vm, vm.get_member(table, "ALIASNAME")) == normalized(vm, name):
                return vm.get_member(table, "FILENAME")
    return ""


def open_system(vm, name=None, shared=None, readonly=None, *_):
    filename = get_table(vm, name)
    return vm.invoke("FILE", [filename]) and vm.invoke(
        "NETUSE", [filename, name, shared is not False, readonly is True]
    )


def info_db(vm, name=None, *_):
    filename = get_table(vm, name)
    obj = None
    if vm.invoke("FILE", [filename]) and vm.invoke("NETUSE", [filename, "", None, True]):
        obj = vm.get_member(vm.invoke("DBINFO", []), "GET", [])
    vm.get_member(obj, "SHOW", [])
    return obj


def db_schema(specs):
    return [[name.upper(), kind, int(width), 0] for name, kind, width in (s.split(":") for s in specs.split())]


def create_table(vm, kind=None, filename=None, *_):
    kind = normalized(vm, kind or "").strip(" ")
    key = None
    if kind == "USER":
        fields = (
            "LOGINNAME:C:15 LONGNAME:C:30 SIGNUM:C:5 LEVEL:M:10 PASSWORD:M:10 FLAGS:M:10 MAILBOX:M:10 NOTEPAD:M:10"
        )
        key = "UPPER(LOGINNAME)"
    elif kind == "EVENTS":
        fields = "EREIGNIS:C:35 ZEIT:C:8 DATUM:D:8 USER:C:15 ZUSATZ:C:80 SYSTEMUSER:L:1 DEV:L:1 CRITICAL:L:1"
    elif kind == "PRINTER":
        fields = "PRINTNAME:C:20 PRT2DEV:L:1 DEVICE:C:4 PRT2FILE:L:1 FILENAME:C:12 NUMERIZE:L:1"
        codes = "RESET 10CPI 12CPI 6LPI 8LPI COMPRON COMPROFF BOLDON BOLDOFF ULINON ULINOFF ITALON ITALOFF WIDEON WIDEOFF SPC1 SPC2 SPC3"
        fields += "".join(" P_" + code + ":C:30" for code in codes.split())
        fields += " P_SPC1SEND:C:1 P_SPC2SEND:C:1 P_SPC3SEND:C:1"
        key = "UPPER(PRINTNAME)"
    elif kind == "COLORS":
        fields = "USERMATCH:C:20"
        fields += "".join(f" {prefix}{i:02}:C:2" for i in range(1, 21) for prefix in ("FORE", "BACK", "ATTR"))
        key = "UPPER(USERMATCH)"
    elif kind == "EQUATION":
        fields = "EQID:C:10 ORG:M:10 ORGTYPE:C:1 EQ:M:10 EQTYPE:C:1"
        key = "EQID"
    else:
        return
    vm.invoke("DBCREATE", [filename, db_schema(fields)])
    if key and vm.invoke("NETUSE", [filename, kind, False]):
        try:
            vm.work_areas.current.create_index(vm.invoke("DELEXT", [filename]) + ".NT1", key)
        finally:
            vm.invoke("NETCLOSE", [kind])


def default_tables(vm, kind=None, *_):
    if normalized(vm, kind or "").strip(" ") == "USER":
        user = vm.invoke("USER", [])
        levels = create(vm, "LEVEL")
        for who, initials in (("Supervisor", "SV"), ("Developer", "DEV")):
            vm.get_member(levels, "ADD", [who])
            vm.get_member(user, "NEW", [who, who, initials, "reitcom", levels])
            vm.get_member(user, "GET", [])
            if vm.get_member(user, "ERROR") > 0:
                vm.get_member(user, "SAVE", [])


def sdb_object(vm, *_):
    filename = vm.invoke("SYSDBNAME", [])
    previous = vm.work_areas.selected
    profile = create(vm, "PROFILE", filename)
    if vm.invoke("SDBUSE", [filename, "RC_SYS_DB"]):
        try:
            for i in range(1, vm.invoke("RECCOUNT", []) + 1):
                vm.invoke("DBGOTO", [i])
                vm.terminal.write(0, 0, vm.display_value(i))
                vm.get_member(
                    profile,
                    "SETVAR",
                    [vm.work_areas.field_get(None, k) for k in ("VARSECTION", "VARNAME", "VALUE")],
                )
        finally:
            vm.invoke("SDBCLOSE", [])
            vm.db_select_area(previous)
    return profile


def user_new(vm, obj, long=None, login=None, signum=None, password=None, level=None, *_):
    init_system(vm)
    return assign(
        obj,
        LONGNAME=long,
        LOGINNAME=login,
        SIGNUM=signum,
        PASSWORD="" if password is None else password,
        LEVEL=assign_reference(level, create(vm, "LEVEL")) if argument(level) is None else argument(level),
        AUTHENTIC=False,
        ERROR=0,
    )


def user_save(vm, obj, mailbox=None, notepad=None, flags=None, *_):
    if open_system(vm, "USER"):
        try:
            values = obj.values
            found = vm.invoke("DBSEEK", [values["LOGINNAME"]])
            if (found or vm.invoke("NETAPPEND", [])) and vm.invoke("NETRLOCK", []):
                row = {k: values[k] for k in ("LOGINNAME", "LONGNAME", "SIGNUM")}
                row.update(
                    PASSWORD=vm.invoke("ENCRYPT", [values["PASSWORD"]]),
                    LEVEL=vm.invoke("LEVEL2STR", [values["LEVEL"]]),
                    MAILBOX=mailbox or "",
                    NOTEPAD=notepad or "",
                    FLAGS=flags or "",
                )
                for field, value in row.items():
                    vm.work_areas.field_put(None, field, value)
        finally:
            vm.invoke("NETCLOSE", ["USER"])
    return obj


def user_get(vm, obj, *_):
    values = obj.values
    if open_system(vm, "USER"):
        try:
            if vm.invoke("DBSEEK", [values["LOGINNAME"]]):
                for field in ("LOGINNAME", "LONGNAME", "SIGNUM"):
                    values[field] = character_value(vm.work_areas.field_get(None, field))
                values.update(
                    PASSWORD=vm.invoke("DECRYPT", [vm.work_areas.field_get(None, "PASSWORD")]),
                    LEVEL=vm.invoke("STR2LEVEL", [vm.work_areas.field_get(None, "LEVEL")]),
                    ERROR=0,
                )
            else:
                values["ERROR"] = 1
        finally:
            vm.invoke("NETCLOSE", ["USER"])
    return obj


def user_check(vm, obj, *_):
    values = obj.values
    if open_system(vm, "USER"):
        try:
            if vm.invoke("DBSEEK", [normalized(vm, values["LOGINNAME"])]):
                saved = vm.invoke("DECRYPT", [vm.work_areas.field_get(None, "PASSWORD")])
                values["AUTHENTIC"] = normalized(vm, values["PASSWORD"]).strip(" ") == normalized(vm, saved).strip(
                    " "
                )
        finally:
            vm.invoke("NETCLOSE", ["USER"])
    if values["AUTHENTIC"]:
        user_get(vm, obj)
        return True
    return False


def user_info(vm, obj, *_):
    f = obj.values
    text = (
        f"User     {(f['LONGNAME'] or '?').strip()}|Login    {f['LOGINNAME'].strip()}|"
        f"Signum   {(f['SIGNUM'] or '?').strip()}|Pass     {'√' if f['PASSWORD'] else ''}|"
        f"Auth'd   {'√' if f['AUTHENTIC'] else 'X'}|Level    {len(f['LEVEL'].values['LEVELS'])}"
    )
    vm.invoke("NACHFRAGE", ["User-Info", text, [" OK "]])
    return obj


def close_system(vm, name=None, *_):
    vm.invoke("NETCLOSE", [name])


def user_login(vm, obj, *_):
    from .oop_menus import put, panel, border
    from .runtime import Cell

    top = (vm.terminal.row_count - 4) // 2
    left = (vm.terminal.column_count - 29) // 2
    bounds = top - 1, left, top + 3, left + 29
    original = vm.savescreen(*bounds)
    user_new(vm, obj)
    colors = mem(vm, "_RCS_COLOR")

    def color(name):
        return vm.get_member(vm.get_member(colors, name), "COLOR", [])

    def prompt(label, cell, secret=False):
        panel(vm, (top, left, top + 2, left + 27), color("STANDARD"), color("SHADOW"))
        put(vm, top + 1, left + 2, label, color("STANDARD"))
        border(vm, (top, left, top + 2, left + 27), color("BORDER"))
        vm.terminal.set_cursor_style(1)
        fields = []
        vm.form.add(
            fields,
            top + 1,
            left + 11,
            cell,
            None,
            None,
            name="CPASSWORD" if secret else "CLOGIN",
            color="N/N" if secret else color("ENHANCED"),
        )
        read_form(vm, fields)
        vm.terminal.set_cursor_style(0)
        return cell.value.strip(" ")

    login_field, password_field = Cell(" " * 15), Cell(" " * 15)
    while not (login := prompt("Login", login_field)):
        continue
    while True:
        vm.invoke("COLORWIN", [top, left + 2, top + 3, left + 29, color("SHADOW")])
        put(vm, top - 1, left, vm.center("User " + login_field.value, 28, True), color("SELECTED"))
        password = prompt("Password", password_field, True)
        vm.terminal.restore_screen(*bounds, original)
        assign(obj, LOGINNAME=login, PASSWORD=password)
        if user_check(vm, obj):
            break
        german = mem(vm, "_RCS_LANGUAGE") == "GER"
        options = [" Neueingabe ", " Abbrechen "] if german else [" Repeat ", " Cancel "]
        title = "Fehler" if german else "Error"
        msg = f"Passwort für '{login}' ist falsch." if german else f"Password for user '{login}' is wrong."
        if vm.invoke("NACHFRAGE", [title, msg, options]) == options[1].strip():
            break
    return obj


TABLE_FUNCTIONS = {
    "REITCOMSYSINIT": init_system,
    "FINDPATH": find_path,
    "SETRCSYSTAB": set_system,
    "INFORCSYSTAB": info_system,
    "GETSYSTABLE": get_table,
    "OPENSYSDB": open_system,
    "CLOSESYSDB": close_system,
    "INFOSYSDB": info_db,
    "SYSTABLE": widget(
        "SYSTABLE",
        "PATH DATABASES",
        {"INITIALIZE": table_init, "INFO": table_info},
        references={"INITIALIZE": (0, 1)},
    ),
    "SYSTABCRT": create_table,
    "SYSTABDEF": default_tables,
    "SDB2OBJECT": sdb_object,
    "USER": widget(
        "USER",
        "LONGNAME LOGINNAME SIGNUM PASSWORD AUTHENTIC LEVEL ERROR",
        {
            "NEW": user_new,
            "SAVE": user_save,
            "GET": user_get,
            "CHECK": user_check,
            "INFO": user_info,
            "LOGIN": user_login,
        },
        references={"NEW": (4,)},
    ),
}
