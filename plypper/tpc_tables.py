"""Database browsers, input masks, schema extension and locks from TPC.LIB."""

from contextlib import contextmanager

from .choice import achoice
from .dates import ClipperDate
from .dbedit import COLUMN_KEYS, ROW_KEYS, DBEdit
from .dbf import Table
from .locking import TableLockedError
from .numeric import number_text
from .oop import DOUBLE_FRAME, ScreenSnapshot
from .storage import atomic_write
from .terminal import color_attribute


def dialog(vm, name, args):
    from .tpc import TPC_FUNCTIONS
    if name in vm.routines:
        return vm.invoke(name, args)
    return TPC_FUNCTIONS[name](vm, *args)


def db_status(vm, row=None):
    db, screen = vm.work_areas.current, vm.terminal
    text = (f" Datenbank: {db.alias.capitalize()} ≡ Datensätze: {db.lastrec()} "
            f"≡ Aktuell: {db.recno()}")
    screen.write(screen.row_count - 1 if row is None else int(row), 0,
                 text.ljust(screen.column_count)[:screen.column_count])


def cleanup(vm):
    from .tpc import flag
    saved = ScreenSnapshot(vm.terminal)
    try:
        flag(vm, "Einen Augenblick. Neuorganisation ...", 12, 20)
        vm.work_areas.current.pack()
    finally:
        saved.restore()


def xappend(vm, name=None, mask=None, show_status=None):
    if name is None or mask is None:
        return
    areas = vm.work_areas
    if not areas.paths.location(name, "", search=True).is_file():
        dialog(vm, "WAITFORKEY", [f"Datenbank {name} ist nicht zu finden ..."])
        return
    areas.use(name=name)
    while True:
        areas.current.append()
        vm.invoke(mask.strip().upper(), [])
        db_status(vm)
        while True:
            vm.terminal.set_cursor_style(1)
            vm.read_get_fields(vm.tools_get_list())
            vm.terminal.set_cursor_style(0)
            if dialog(vm, "JANEIN", ["Überprüfung", "Diese Daten übernehmen ?"]) != "NEIN":
                break
            if dialog(vm, "JANEIN", ["Keine Übernahme", "Wollen Sie die Dateneingabe beenden ?"]) == "JA":
                areas.current.delete()
                return


def add_field(vm, *args):
    if len(args) != 5:
        return 2
    filename, name, kind, width, decimals = args
    areas = vm.work_areas
    if not vm.db_use(False, None, filename, None, False):
        return 4
    db = areas.current
    try:
        if db.field_pos(name):
            return 1
        table = db.area()
        cdx = db.driver == "DBFCDX"
        new = Table.create(table.path, [*db.structure(), (name, kind, width, decimals)],
                           cdx=cdx, memo_block=db.memo_block)
        if table.memo is not None:
            new.memo = table.memo
        # The original copies every field from every physical record. Its new
        # records start undeleted, including rows marked deleted in the backup.
        blank = b" " * (new.record_size - table.record_size)
        new.records = [bytearray(b" " + record[1:] + blank) for record in table.records]
        backup = areas.paths.location(str(table.path.with_suffix(".DBK")), "")
        atomic_write(backup, table.path.read_bytes())
        indexes = [index.rebuild(new) for index in db.indexes]
        new.write(db.index_writes(indexes))
    finally:
        areas.close_area()
    areas.close_all()
    return 0


def retry(vm, operation, seconds, interval):
    remaining = 10 if seconds is None else seconds
    forever = remaining == 0
    while True:
        try:
            if operation():
                return True
        except TableLockedError:
            pass
        if not forever and remaining <= 0:
            dialog(vm, "WAITFORKEY", ["Datenbank ist momentan gesperrt"])
            return False
        vm.terminal.pause(int(interval * 1000))
        remaining -= interval


def net_use(vm, filename=None, exclusive=None, seconds=None):
    if seconds is not None and seconds < 0:
        dialog(vm, "WAITFORKEY", ["Datenbank ist momentan gesperrt"])
        return False

    def open_table():
        return vm.db_use(False, None, filename, None, exclusive is False, False)
    return retry(vm, open_table, seconds, 1)


def net_append(vm, seconds=None):
    def append():
        try:
            vm.work_areas.current.append()
        except ValueError as exc:
            if str(exc) != "Cannot lock the new DBF record":
                raise
            return False
        return True
    return retry(vm, append, seconds, 0.5)


def public(vm, name, value):
    from .runtime import Cell
    cell = vm.public.setdefault(name, Cell())
    cell.value = value


def color(vm, name, default):
    cell = vm.find_memvar(name)
    return cell.value if cell and isinstance(cell.value, str) else default


@contextmanager
def panel(vm, bounds):
    from .tpc import shadow_box
    screen = vm.terminal
    saved = ScreenSnapshot(screen)
    try:
        screen.set_color(color(vm, "CSTATCOL", "N/BG,BG+/B"))
        shadow_box(screen, bounds)
        yield screen
    finally:
        saved.restore()


def sheet(vm):
    db = vm.work_areas.current
    lines = []
    for pos, field in enumerate(db.area().fields, 1):
        value = db.field_get(pos)
        if field.kind == "D":
            value = vm.dates.render(value)
        elif field.kind == "L":
            value = "Wahr" if value else "Falsch"
        elif field.kind == "N":
            value = number_text(value)
        elif field.kind == "M":
            value = "Notizfeld !"
        lines.append((field.name.capitalize() + " ").ljust(12, ".") + " " + value)
    with panel(vm, (4, 3, 20, 74)) as screen:
        achoice(screen, vm.evaluate_macro, vm.invoke, 6, 5, 18, 72, lines)


def struct_info(vm):
    labels = {"C": "Alphanumerisch", "N": "Numerisch", "D": "Datum", "M": "Memo", "L": "Logisch"}
    lines = [f"{name.capitalize():12}{labels.get(kind, 'Unbekannt'):16}{length:10}  {dec:10}  "
             for name, kind, length, dec in vm.work_areas.current.structure()]
    with panel(vm, (4, 3, 20, 74)) as screen:
        screen.write(5, 5, "STRUKTURINFORMATION".ljust(68),
                     color_attribute(color(vm, "CSHEETCOL", "BG+/B,N/BG").split(",")[0]))
        screen.write(6, 5, "Feldname    Feldtyp              Länge    Dezimale".ljust(68))
        achoice(screen, vm.evaluate_macro, vm.invoke, 8, 5, 19, 72, lines)


def file_info(vm):
    db = vm.work_areas.current
    table = db.area()
    year, month, day = table.header[1:4]
    updated = ClipperDate.from_parts(1900 + year if year >= 80 else 2000 + year, month, day)
    entries = [(7, "Datenbank im aktuellen Zugriff", db.alias),
               (8, "Datum der letzten Modifikation", vm.dates.render(updated)),
               (10, "Länge des Headers", number_text(len(table.header))),
               (11, "Datensatzlänge", number_text(table.record_size)),
               (12, "Platzbedarf Datenbank auf Speichermedium",
                number_text(len(table.header) + table.record_size * db.lastrec() + 1)),
               (14, "Anzahl der Felder", number_text(len(table.fields))),
               (15, "Anzahl der Datensätze", number_text(db.lastrec()))]
    with panel(vm, (3, 8, 17, 70)) as screen:
        screen.write(5, 10, "DATEIINFORMATION ...")
        for row, label, value in entries:
            screen.write(row, 10, (label + " ").ljust(44, ".") + " " + value)
        vm.inkey(0)


def key_help(vm):
    lines = [("Pfeiltasten", "Cursor bewegen"), ("Bild auf/ab", "Seitenweise blättern"),
             ("Tab / Umschalt+Tab", "Spalte wechseln"), ("Strg+Bild auf", "Dateianfang"),
             ("Strg+Bild ab", "Dateiende"), ("Pos1 / Ende", "Erste / letzte Spalte"),
             ("Strg+Pfeiltaste", "Seitlich blättern"), ("F1", "Dateiinformation"),
             ("F2", "Dateistruktur"), ("F5", "Zu einem Datensatz springen"),
             ("F7", "Im Feld suchen"), ("Umschalt+F7", "Weitersuchen"),
             ("F10", "Hilfe"), ("Leertaste", "Ein-Seiten-Darstellung")]
    with panel(vm, (3, 3, 21, 76)) as screen:
        for row, (key, action) in enumerate(lines, 5):
            screen.write(row, 7, f"{key:19}{action}")
        vm.inkey(0)


def selected_field(vm):
    db = vm.work_areas.current
    view = getattr(vm, "tpc_browse", None)
    if view is not None:
        pos = view.selected_column
    else:
        cell = vm.find_memvar("DBOBJECT")
        pos = int(cell.value.get("COLPOS")) - 1 if cell and cell.value is not None else 0
    return pos, db.area().fields[pos - 1] if 1 <= pos <= len(db.area().fields) else None


def refresh(vm):
    view = getattr(vm, "tpc_browse", None)
    if view is not None:
        view.anchor_view()
    else:
        cell = vm.find_memvar("DBOBJECT")
        if cell and cell.value is not None:
            cell.value.send("REFRESHALL", [])
            # Re-anchor a caller-supplied TBrowse at the record selected by
            # this command, even when its previous viewport was near EOF.
            cell.value.displayed_row = None
            cell.value.send("FORCESTABLE", [])


def letter_first(vm, key):
    db = vm.work_areas.current
    pos, field = selected_field(vm)
    if field is None or field.kind != "C":
        dialog(vm, "WAITFORKEY", ["Tastensuche nur bei alphanumerischen Feldern möglich ..."])
        return
    char = vm.chr(int(key)).lower()
    direction = -1 if db.field_get(pos)[:1] > char else 1
    while not db.eof() and not db.bof() and db.field_get(pos)[:1].lower() != char:
        db.skip(direction)
    if db.bof():
        db.go_bottom()
    elif db.eof():
        db.go_top()
    refresh(vm)


def jump(vm):
    db = vm.work_areas.current
    text = dialog(vm, "EINGABE", ["Springen auf Satz ...", "Geben Sie die Satznummer ein:",
                                  number_text(db.recno()), 10, "X" * 10])
    position = vm.invoke("VAL", [text])
    if position > db.lastrec():
        dialog(vm, "WAITFORKEY", ["Bereich größer als existente Datensätze. Springe ans Ende ..."])
        db.go_bottom()
    else:
        db.go_to(int(position))
    refresh(vm)


def search(vm):
    db = vm.work_areas.current
    pos, field = selected_field(vm)
    if field is None or field.kind not in ("N", "C"):
        dialog(vm, "WAITFORKEY", ["Dieser Feldtyp läßt kein Suchen zu ..."])
        return
    numeric = field.kind == "N"
    width = len(number_text(db.field_get(pos))) if numeric else field.length
    title = ("Suchen nach Wert in ... " if numeric else "Suchen nach ... ") + field.name
    prompt = "Geben Sie einen Wert ein:     " if numeric else "Geben Sie ein Suchkriterium ein:"
    value = dialog(vm, "EINGABE", [title, prompt, " " * width, width, ("9" if numeric else "X") * width])
    public(vm, "SUCHSPEZ", value if numeric else value.strip())
    if vm.terminal.last_key == 27:
        return
    position = db.recno()
    fold = not numeric and dialog(vm, "JANEIN", ["Schreibweise ...", "Groß-/Kleinschreibung ignorieren?"]) == "JA"
    within = fold and dialog(vm, "JANEIN", ["Suchposition ...", "Auch innerhalb der Felder suchen?"]) == "JA"

    def matches():
        stored = db.field_get(pos)
        sought = value.strip()
        if numeric:
            return number_text(stored).strip() == sought
        if fold:
            stored, sought = stored.lower(), sought.lower()
        if within:
            return sought in stored
        return vm.array_equal(stored, sought)

    db.locate(matches)
    if not db.found:
        dialog(vm, "WAITFORKEY", ["Suchwert wurde nicht gefunden ..." if numeric
                                 else "Suchspezifikation wurde nicht gefunden ..."])
        db.go_to(position)
    refresh(vm)


def search_more(vm):
    db = vm.work_areas.current
    position = db.recno()
    db.continue_locate()
    if not db.found:
        dialog(vm, "WAITFORKEY", ["Keine weiteren Sätze gefunden ..."])
        db.go_to(position)
    refresh(vm)


def run_browse(vm, title, top, left, bottom, right, stat, sheet_color, extended):
    db, screen = vm.work_areas.current, vm.terminal
    if db.table is None:
        return
    from .tpc import snapshot
    top = 1 if top is None else int(top)
    left = 0 if left is None else int(left)
    bottom = screen.row_count - 2 if bottom is None else int(bottom)
    right = screen.column_count - 1 if right is None else int(right)
    saved = snapshot(screen, top - 1, left, bottom + 1, right)
    previous = getattr(vm, "tpc_browse", None)
    if extended:
        public(vm, "CSTATCOL", stat)
        public(vm, "CSHEETCOL", sheet_color)
        public(vm, "SUCHSPEZ", "")
        vm.dates.set_style("GERMAN")
    try:
        screen.set_cursor_style(0)
        screen.set_color(sheet_color)
        screen.box_rectangle(top, left, bottom, right, DOUBLE_FRAME, " ", None)
        attribute = color_attribute(stat.split(",")[0])
        screen.write(0, 0, title.ljust(80)[:80], attribute)
        footer = " [F1]Info [F2]Struktur [F5]Gehezu [F7]Suchen [F10]Hilfe" if extended else " Status:"
        screen.write(screen.row_count - 1, 0, footer.ljust(80)[:80], attribute)
        fields = [f.name for f in db.table.fields]
        bounds = (top + 1, left + 1, bottom - 1, right - 1)
        view = DBEdit(db, screen, vm.evaluate_macro, vm.dates, bounds,
                      ['IIF(DELETED(),"*"," ")', *fields], None,
                      ["\x0f" if extended else "Del", *(f.capitalize() for f in fields)], " ", " ", " ", None)
        vm.tpc_browse = view
        helpers = {32: sheet, 28: file_info, -1: struct_info, -4: jump, -6: search,
                   -9: key_help, -16: search_more}
        move = None
        while vm.inkey() != 27:
            # TBrowse executes its requested movement during the following
            # stabilization; ESC at the outer poll cancels that pending move.
            if move is not None:
                view.move_key(move)
                move = None
            view.paint(True)
            if extended:
                status = f"          Satz: {db.recno()} von {db.lastrec()}"
                screen.write(0, max(0, 79 - len(status)), status, attribute)
                edge = "Dateiende erreicht" if view.hit_bottom else "Dateianfang erreicht" if view.hit_top else ""
                screen.write(screen.row_count - 1, 59, edge.rjust(20), attribute)
            key = vm.inkey(0)
            if key == 27:
                screen.keyboard("")
                break
            if extended and key == 13:
                break
            key = {9: 4, 271: 19}.get(key, key)
            if key in ROW_KEYS or key in COLUMN_KEYS:
                move = key
                continue
            if extended and key in helpers:
                helpers[key](vm)
            elif extended and 64 < key < 123:
                letter_first(vm, key)
            else:
                screen.keyboard(vm.chr(key))
    finally:
        vm.tpc_browse = previous
        saved.restore()
        if not extended:
            screen.set_cursor_style(0)


def xbrowse(vm, title=None, top=None, left=None, bottom=None, right=None, stat=None, sheet_color=None):
    run_browse(vm, " Tabellendarstellung ..." if title is None else title, top, left, bottom, right,
               stat or "N/BG,BG+/B", sheet_color or "BG+/B,N/BG", True)


def browse(vm, top=None, left=None, bottom=None, right=None, filename=None):
    run_browse(vm, " Browse und Edit ..... " + (filename or "").upper(), top, left, bottom, right,
               "N/BG", "BG+/B,N/BG", False)


TPC_TABLES = {
    "XBROWSE": xbrowse, "BROWSE": browse, "LETTER1ST": letter_first, "SHEET": sheet,
    "DATEIINFO": file_info, "STRUCTINFO": struct_info, "JUMP2": jump, "SEARCH": search,
    "KEYHELP": key_help, "SEARCHMORE": search_more,
    "XAPPEND": xappend, "DBSTATUS": db_status, "CLEANUP": cleanup, "ADDFIELD": add_field,
    "NETAPPEND": net_append, "NETUSE": net_use,
    "NETFLOCK": lambda vm, seconds=None: retry(vm, vm.work_areas.current.lock_table, seconds, 0.5),
    "NETRLOCK": lambda vm, seconds=None: retry(vm, vm.work_areas.current.lock_record, seconds, 0.5),
}
