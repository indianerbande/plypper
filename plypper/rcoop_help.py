"""RCOOP's indexed context-help records and text-mode browser/editor."""

import textwrap

from .memo import character_value
from .get_controls import GetControl
from .locking import TableLockedError
from .oop_menus import border, panel, put
from .rcoop_profile import read_form, widget
from .rcoop_tables import db_schema, mem


FIELDS = "HELPID P_NAME P_LINE P_VARIABLE SEEALSO HELPTEXT POSTOP POSLEFT POSBOTTOM POSRIGHT CENTERED".split()


def read_entry(vm, obj, *_):
    v = obj.values
    for name in FIELDS:
        v[name] = character_value(vm.work_areas.field_get("HELP", name))
    if v["CENTERED"]:
        height = v["POSBOTTOM"] - v["POSTOP"] + 1
        width = v["POSRIGHT"] - v["POSLEFT"] + 1
        v["POSTOP"] = int((vm.terminal.row_count - 1 - height) / 2)
        v["POSLEFT"] = int((vm.terminal.column_count - 1 - width) / 2)
        v["POSBOTTOM"], v["POSRIGHT"] = v["POSTOP"] + height - 1, v["POSLEFT"] + width - 1
    v["SEEALSOARRAY"] = [ref.strip(" ") for ref in v["SEEALSO"].split(",") if ref.strip(" ")]
    return obj


def write_entry(vm, obj, *_):
    for name in FIELDS:
        vm.work_areas.field_put("HELP", name, obj.values[name])
    return obj


def create_help(vm, *_):
    specs = (
        "HELPID:C:20 P_NAME:C:20 P_LINE:N:5 P_VARIABLE:C:20 SEEALSO:M:10 HELPTEXT:M:10 "
        "POSTOP:N:2 POSLEFT:N:2 POSBOTTOM:N:2 POSRIGHT:N:2 CENTERED:L:1"
    )
    vm.invoke("DBCREATE", [mem(vm, "DBFHELP"), db_schema(specs)])


def create_index(vm, *_):
    if vm.db_use(False, None, mem(vm, "DBFHELP"), None, False):
        try:
            vm.work_areas.current.create_index(
                mem(vm, "NTXHELP"), "LEFT(P_NAME+SPACE(20),20)+LEFT(P_VARIABLE+SPACE(20),20)"
            )
        finally:
            vm.work_areas.close_area()


def open_help(vm, exclusive=False, tries=None, *_):
    for _ in range(max(0, int(10 if tries is None else tries))):
        try:
            opened = vm.db_use(True, None, mem(vm, "DBFHELP"), "HELP", not exclusive)
        except TableLockedError:
            continue
        if opened:
            vm.db_set_index(mem(vm, "NTXHELP"))
            return True
    return False


def close_help(vm, *_):
    area = vm.work_areas.select("HELP")
    if area:
        previous = vm.work_areas.selected
        vm.work_areas.select_area(area)
        vm.work_areas.close_area()
        vm.work_areas.select_area(previous)


def lock_help(vm, tries=None, *_):
    for _ in range(max(0, int(10 if tries is None else tries))):
        if vm.work_areas.field_area("HELP").lock_record():
            return True
    return False


def add_help(vm, tries=None, *_):
    if lock_help(vm, tries):
        vm.work_areas.field_area("HELP").append()
        return True
    return False


def help_sysdb(vm, section=None, variable=None, *_):
    section = (section or "").strip(" ").upper()
    if section == "COLORS":
        return vm.invoke("SELECTCOLOR", []).rstrip(" ")
    labels = {
        "DEFAULTPRINTER": "Standarddrucker auswählen",
        "EVENTPRINTER": "Drucker für Ereignisse auswählen",
        "JOURNALPRINTER": "Drucker für Journal auswählen",
    }
    title = labels.get((variable or "").strip(" ").upper())
    if section == "PRINT" and title:
        return vm.invoke("GETPRINTER", [title, True]).rstrip(" ")
    return ""


def context_help(vm, proc=None, line=None, variable=None, *_):
    from .runtime import Cell

    previous = vm.work_areas.selected
    binding = vm.set_key(28, None)
    vm.private.append({"NTIEFE": Cell(0)})
    try:
        if proc == "EDITVALUE" and variable == "CVALUE":
            if vm.work_areas.select("RC_SYS_DB"):
                text = help_sysdb(
                    vm, *(vm.work_areas.field_get("RC_SYS_DB", n) for n in ("VARSECTION", "VARNAME"))
                )
                if text.strip(" "):
                    vm.terminal.keyboard(text)
        else:
            name = vm.apply_binary("ADD", proc, " " * 20)[:20]
            var = vm.apply_binary("ADD", variable, " " * 20)[:20]
            if not find_help(vm, name, line, var):
                vm.invoke("WAITFORKEY", ["Keine Hilfe verfügbar"])
    finally:
        vm.private.pop()
        vm.db_select_area(previous)
        vm.set_key(28, binding)
    return True


def find_help(vm, proc=None, line=None, variable=None, *_):
    found = False
    if open_help(vm):
        try:
            found = vm.work_areas.seek(vm.apply_binary("ADD", proc, variable))
            if mem(vm, "_SUPERVISOR"):
                edit_help(vm, None if found else proc, line, variable)
                found = True
            elif found:
                show_help(vm)
        finally:
            close_help(vm)
    return found


def resource(vm, obj, editing=False, *_):
    v = obj.values
    top, left, bottom, right = (v[k] for k in ("POSTOP", "POSLEFT", "POSBOTTOM", "POSRIGHT"))
    width = right - left + 1
    title = (v["HELPID"].strip(" ") or "Hilfe") + f" ({mem(vm, 'NTIEFE') + 1})"
    base, border_color, sel = (mem(vm, k) for k in ("COLHELPTEXT", "COLHELPBORDER", "COLHELPSEL"))
    panel(vm, (top, left, bottom, right), base, mem(vm, "COLSHADOW"))
    put(vm, top, left, vm.center(title, width, True), sel)
    for r, text in ((top + 1, ""), (top + 2, " Siehe auch:"), (bottom - 1, ""), (bottom, "")):
        put(vm, r, left, text[:width].ljust(width), border_color)
    border(vm, (top + 3, left, bottom - 2, right), border_color, sunken=bool(editing))


def see_also(vm, top, left, bottom, right, refs, editing=False, *_):
    colors = [mem(vm, key) for key in ("COLHELPUNSEL", "COLHELPSEL", "COLHELPBORDER")]
    prior = vm.terminal.set_color(",".join(colors[:2]))
    width = right - left + 1
    try:
        if editing:
            pos = left + 13
            for ref in refs:
                put(vm, top + 2, pos, " " + ref + " ", colors[0])
                pos += len(ref) + 3
            if refs:
                put(vm, bottom - 1, left, vm.center("Ende mit [CTRL-W]", width, True), colors[2])
        elif not refs:
            put(vm, bottom - 1, left, vm.center("Zurück mit [ESC]", width, True), colors[2])
            while vm.inkey(0) != 27:
                continue
        else:
            choice = 0
            while True:
                vm.form.prompt(top + 2, left + 13, " " + refs[0] + " ")
                for i in range(1, len(refs)):
                    vm.form.prompt(top + 2, left + 16 + len(refs[i - 1]), refs[i])
                put(vm, bottom - 1, left, vm.center("Auswahl oder [ESC]", width, True), colors[2])
                choice = vm.form.menu(choice)
                if choice == 0:
                    break
                search_ref(vm, refs[choice - 1])
    finally:
        vm.terminal.set_color(prior)


def search_ref(vm, ref=None, *_):
    area = vm.work_areas.field_area("HELP")
    previous = area.recno()
    try:
        area.go_top()
        while not area.eof():
            if vm.work_areas.field_get("HELP", "HELPID").strip(" ").upper() == vm.alltrim(ref).upper():
                show_help(vm, 1)
                return
            area.skip()
        vm.invoke("WAITFORKEY", ["Verweis nicht gefunden"])
    finally:
        area.go_to(previous)


def show_help(vm, increment=0, *_):
    depth = mem(vm, "NTIEFE") + (increment or 0)
    vm.set_memvar("NTIEFE", depth)
    try:
        if depth >= mem(vm, "NMAXHELPDEEP"):
            vm.invoke(
                "NACHFRAGE",
                [
                    "Systeminfo",
                    "Die maximale Verschachtelungstiefe ist erreicht.|"
                    "Bitte schließen Sie die Hilfefenster mit [ESC].| |"
                    "Falls Sie eine größere Anzahl an Verschachtelungen|"
                    "wünschen, so können Sie diese mittels der System-|"
                    "Variable 'System:MaxHelpRecursions' höher setzen.|"
                    "Ein zu hoher Wert kann jedoch einen Systemabsturz|nach sich ziehen.",
                    [" OK "],
                ],
            )
            return
        obj = read_entry(vm, vm.invoke("HELPENTRY", []))
        v = obj.values
        bounds = tuple(v[k] for k in ("POSTOP", "POSLEFT", "POSBOTTOM", "POSRIGHT"))
        top, left, bottom, right = bounds
        saved_bounds = top, left, bottom + 1, right + 2
        before = vm.savescreen(*saved_bounds)
        original = vm.terminal.set_color()
        try:
            resource(vm, obj)
            color = mem(vm, "COLHELPTEXT")
            vm.terminal.set_color(color)
            width = max(1, right - left - 1)
            lines = []
            for para in v["HELPTEXT"].splitlines():
                lines.extend(textwrap.wrap(para, width) or [""])
            for i in range(bottom - top - 6):
                put(vm, top + 4 + i, left + 1, (lines[i] if i < len(lines) else "").ljust(width), color)
            see_also(vm, *bounds, v["SEEALSOARRAY"])
        finally:
            vm.terminal.set_color(original)
            vm.terminal.restore_screen(*saved_bounds, before)
    finally:
        vm.set_memvar("NTIEFE", depth - 1)


def help_info(vm, obj, *_):
    from .runtime import Block

    top, left = (vm.terminal.row_count - 8) // 2, (vm.terminal.column_count - 56) // 2
    bounds = top, left, top + 8, left + 58
    before = vm.savescreen(*bounds)
    v = obj.values
    v["SEEALSO"] = (v["SEEALSO"] or "")[:200].ljust(200)
    edits = [
        ("HELPID", 1, 12, "X" * 20),
        ("P_NAME", 2, 12, "X" * 20),
        ("P_VARIABLE", 3, 12, "X" * 20),
        ("P_LINE", 4, 12, "99999"),
        ("POSTOP", 1, 45, "99"),
        ("POSLEFT", 1, 48, "99"),
        ("POSBOTTOM", 4, 50, "99"),
        ("POSRIGHT", 4, 53, "99"),
        ("SEEALSO", 6, 12, "@S28 " + "X" * 200),
    ]

    def min_span(end, start, required):
        return Block(
            [],
            [
                ["GET_LOCAL", "END"],
                ["GET_LOCAL", "START"],
                ["SUBTRACT"],
                ["CONST", required],
                ["GREATER_EQUAL"],
                ["RETURN"],
            ],
            {"END": vm.member_reference(obj, end, None), "START": vm.member_reference(obj, start, None)},
        )

    try:
        panel(vm, (top, left, top + 7, left + 56), mem(vm, "COLTEXT"), mem(vm, "COLSHADOW"))
        color = mem(vm, "COLTEXT")
        for r, label in ((1, "HilfeID"), (2, "Prozedur"), (3, "Variable"), (4, "Zeile"), (6, "Verweise")):
            put(vm, top + r, left + 2, label, color)
        for r, c, label in (
            (1, 35, "Position"),
            (1, 47, ","),
            (1, 50, "────┐"),
            (2, 36, "(Zeile,"),
            (3, 36, "Spalte)"),
            (2, 45, "│"),
            (3, 45, "│"),
            (2, 54, "│"),
            (3, 54, "│"),
            (4, 45, "└────"),
            (4, 52, ","),
            (6, 42, "Zentriert"),
        ):
            put(vm, top + r, left + c, label, color)
        border(vm, (top, left, top + 7, left + 56), mem(vm, "COLBORDER"))
        checks = {"POSBOTTOM": min_span("POSBOTTOM", "POSTOP", 7), "POSRIGHT": min_span("POSRIGHT", "POSLEFT", 27)}
        fields = []
        for key, row, col, picture in edits:
            vm.form.add(
                fields,
                top + row,
                left + col,
                vm.member_reference(obj, key, None),
                picture,
                checks.get(key),
                name="O:" + key,
                color=mem(vm, "COLSELINPUT"),
            )
        checkbox = GetControl(
            "CHECKBOX",
            (top + 6, left + 52),
            vm.member_reference(obj, "CENTERED", None),
            "O:CENTERED",
            None,
            {},
            vm.eval,
        )
        checkbox.paint(vm.terminal, v["CENTERED"])
        fields.append(checkbox)
        vm.terminal.set_cursor_style(1)
        read_form(vm, fields)
        vm.terminal.set_cursor_style(0)
        if (
            vm.invoke("NACHFRAGE", ["Werteübernahme", "Sollen diese Werte übernommen werden", [" Ja ", " Nein "]])
            == "Ja"
        ):
            if lock_help(vm):
                write_entry(vm, obj)
                return True
            vm.invoke("WAITFORKEY", ["Daten konnten nicht geschrieben werden"])
        return False
    finally:
        vm.terminal.restore_screen(*bounds, before)


def edit_help(vm, proc=None, line=None, variable=None, *_):
    if proc and add_help(vm):
        record = {
            "HELPID": "",
            "P_NAME": proc,
            "P_LINE": line,
            "P_VARIABLE": variable,
            "SEEALSO": "",
            "HELPTEXT": "",
            "POSTOP": 4,
            "POSLEFT": 4,
            "POSBOTTOM": vm.terminal.row_count - 5,
            "POSRIGHT": vm.terminal.column_count - 5,
            "CENTERED": False,
        }
        for name, value in record.items():
            vm.work_areas.field_put("HELP", name, value)
    obj = read_entry(vm, vm.invoke("HELPENTRY", []))
    if not help_info(vm, obj):
        return
    read_entry(vm, obj)
    v = obj.values
    top, left, bottom, right = (v[k] for k in ("POSTOP", "POSLEFT", "POSBOTTOM", "POSRIGHT"))
    bounds = top, left, bottom + 1, right + 2
    saved = vm.savescreen(*bounds)
    old = vm.terminal.set_color()
    try:
        resource(vm, obj, True)
        vm.terminal.set_cursor_style(1)
        vm.terminal.set_color(mem(vm, "COLHELPTEXT"))
        see_also(vm, top, left, bottom, right, v["SEEALSOARRAY"], True)
        v["HELPTEXT"] = vm.invoke("MEMOEDIT", [v["HELPTEXT"], top + 4, left + 1, bottom - 3, right - 1, True])
    finally:
        vm.terminal.set_color(old)
        vm.terminal.set_cursor_style(0)
        vm.terminal.restore_screen(*bounds, saved)
    if lock_help(vm):
        write_entry(vm, obj)


HELP_FUNCTIONS = {
    "HELPENTRY": widget(
        "HELPENTRY",
        "HELPID P_NAME P_LINE P_VARIABLE SEEALSO SEEALSOARRAY HELPTEXT POSTOP POSLEFT POSBOTTOM POSRIGHT CENTERED",
        {"READ": read_entry, "WRITE": write_entry},
    ),
    "CRTHELP": create_help,
    "CRTHINDEX": create_index,
    "HELP": context_help,
    "FINDHELP": find_help,
    "HELP4SYSDB": help_sysdb,
    "SHOWHELP": show_help,
    "EDITHELP": edit_help,
    "SHOWHELPRSC": resource,
    "GETHELPINFO": help_info,
    "OPENHELP": open_help,
    "CLOSEHELP": close_help,
    "LOCKHELP": lock_help,
    "ADDHELP": add_help,
    "LOOK4VERWEIS": see_also,
    "SEARCHREFERENCE": search_ref,
}
