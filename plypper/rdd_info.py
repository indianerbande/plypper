"""CA-Clipper work-area, field, record and order information queries."""

from pathlib import Path

from .blob import db_field_info as blob_field_info, db_info as blob_info
from .cdx_filter import filter_optimization
from .memo import BLOCK_SIZE, FPT_BLOCK
from .numeric import NUMERIC_TYPES


FIELD_ATTRIBUTES = {1: "name", 2: "kind", 3: "length", 4: "decimals"}


def require_area(vm, operation):
    area = vm.work_areas.current
    if area.table is None:
        vm.signal_error(operation, 2001, description="Workarea not in use", gencode=35,
                        subsystem="DBCMD", substitute=False, default=True)
        return None
    return area


def argument_error(vm, operation, subcode):
    return vm.signal_error(operation, subcode, subsystem="DBCMD", substitute=False)


def memo_extension(area):
    if area.table.memo is not None:
        return area.table.memo.path.suffix.upper()
    return area.open_memo_extension or (".FPT" if area.driver == "DBFCDX" else ".DBT")


def memo_block_size(area):
    fallback = FPT_BLOCK if area.driver == "DBFCDX" else BLOCK_SIZE
    return getattr(area.table.memo, "block_size", fallback)


def table_locked(area):
    return area.locks.file_lease is not None and not area.locks.record_leases


TABLE_INFO = {
    1: lambda area: area.driver != "DBFBLOB",  # DBI_ISDBF
    2: lambda area: area.driver != "DBFBLOB",  # DBI_CANPUTREC, a driver capability
    3: lambda area: len(area.table.header),
    4: lambda area: area.last_update(),
    7: lambda area: area.table.record_size,
    8: lambda area: area.record_locks(),
    9: lambda area: (area.memo_extension or ".DBV") if area.driver == "DBFBLOB" else ".DBF",
    10: lambda area: area.open_name,
    20: table_locked,
    26: lambda area: area.bof(),
    27: lambda area: area.eof(),
    28: lambda area: area.filter_text,
    29: lambda area: area.found,
    30: lambda area: len(area.table.fields),
    31: lambda area: len(area.locks.record_leases),
    32: lambda area: area.buffer_valid,
    33: lambda area: area.alias,
    36: lambda area: area.shared,
    37: memo_extension,
    38: lambda area: 0 if area.table.memo is None else None,
    39: memo_block_size,
    101: lambda area: "3.19" if area.driver == "DBFNTX" else None,
    102: lambda area: "3.19" if area.driver == "DBFNTX" else None,
}


def db_info(vm, operation=None, value=None):
    if type(operation) in NUMERIC_TYPES and 201 <= int(operation) <= 210:
        return blob_info(vm, operation, value)
    area = require_area(vm, "DBINFO")
    if area is None:
        return None
    if type(operation) not in NUMERIC_TYPES:
        return argument_error(vm, "DBINFO", 1034)
    code = int(operation)
    if code == 22:  # DBI_CHILDCOUNT
        return len(vm.work_areas.relations.get(vm.work_areas.selected, ()))
    reader = TABLE_INFO.get(code)
    if reader is not None:
        with area.consistent_view():
            return reader(area)
    return None


def db_field_info(vm, operation=None, number=None, value=None):
    if operation in (201, 202, 203, 204, 205):
        return blob_field_info(vm, operation, number, value)
    area = require_area(vm, "DBFIELDINF")
    if area is None:
        return None
    if type(operation) not in NUMERIC_TYPES or type(number) not in NUMERIC_TYPES:
        return argument_error(vm, "DBFIELDINF", 1031)
    attribute = FIELD_ATTRIBUTES.get(int(operation))
    return area.tools_field_info(number, attribute, None) if attribute is not None else None


def record_order_position(area, number):
    if area.index is None:
        return number
    if number == 0:
        number = area.recno()
    return next((ordinal for ordinal, position in enumerate(area.order_positions(), 1)
                 if area.record_number(position) == number), 0)


def db_record_info(vm, operation=None, number=None, value=None):
    area = require_area(vm, "DBRECORDIN")
    if area is None:
        return None
    if type(operation) not in NUMERIC_TYPES or (number is not None and type(number) not in NUMERIC_TYPES):
        return argument_error(vm, "DBRECORDIN", 1032)
    with area.consistent_view():
        code = int(operation)
        implicit = number is None
        number = area.recno() if implicit else int(number)
        if code == 1:  # DBRI_DELETED
            records = area.table.records
            return 1 <= number <= len(records) and records[number - 1][0] == ord("*")
        if code == 2:  # DBRI_LOCKED
            return area.locks.exclusive or number in area.locks.record_leases
        if code == 3:  # DBRI_RECSIZE
            return area.table.record_size
        if code == 4:  # DBRI_RECNO
            if ((implicit or not number) and area.driver == "DBFNTX" and len(area.indexes) == 1
                    and area.index is not None and not area.has_record()):
                # With a single NTX, the blank EOF buffer resolves to record 1
                # for an implicit record query. Explicit record numbers do not.
                number = 1
            return record_order_position(area, number)
        if code == 5:  # DBRI_UPDATED
            return area.record_updated
    return value



def order_name(index):
    return getattr(index, "name", index.path.stem.upper())


def find_order(area, selector, bag):
    orders = area.selectable_indexes()
    if isinstance(selector, str) and selector:
        return next((number for number, index in orders
                     if order_name(index) == selector.upper() and (bag is None or index.path == bag)), 0)
    if type(selector) in NUMERIC_TYPES and selector:
        position = int(selector)
        if area.driver in ("DBFCDX", "DBFMDX") and bag is not None:
            orders = [(i, index) for i, index in orders if index.path == bag]
        return orders[position - 1][0] if 1 <= position <= len(orders) else 0
    return area.order


CDX_KEY_TYPES = {"N": 8, "D": 32, "L": 128, "C": 1024}


def index_path(path):
    try:
        display = path.relative_to(Path.cwd())
    except ValueError:
        display = path
    prefix = ".\\" if len(display.parts) == 1 else ""
    return prefix + str(display).replace("/", "\\")


def index_file_handle(vm, area, index):
    if index is None:
        return 0 if area.driver == "DBFCDX" else None
    return vm.files.open_index(area, index.path, readable=area.driver == "DBFNTX")


def cdx_order_position(area, index, *, visible):
    if index is None and not visible:
        return area.recno()
    recno = area.recno()
    return next((ordinal for ordinal, position in enumerate(area.index_positions(index, visible=visible), 1)
                 if (index.entries[position][1] if index is not None else position + 1) == recno), 0)


def cdx_order_info(vm, area, code, index, value):
    if code in (3, 26, 51, 52):
        order = index if index is not None else area.index
        visible = code in (3, 26)
        if code in (3, 51):
            return cdx_order_position(area, order, visible=visible)
        return sum(1 for _ in area.index_positions(order, visible=visible))
    if code == 4:
        return False
    if code == 10:
        return index_file_handle(vm, area, index)
    if code == 20:
        return index_path(index.path) if index is not None else ""
    if code == 24:
        # CA-Clipper exposes the RDD's item type number here.
        return CDX_KEY_TYPES[index.key.layout.kind] if index is not None else -4096
    if code == 25:
        return index.key.layout.length if index is not None else 0
    if code == 38:
        # KEYVAL reads the controlling order even with another tag selected.
        active = area.index
        if active is not None and area.off_order_record is None and area.position < len(active.entries):
            return active.key.decode(active.entries[area.position][0])
        return None
    if code in (39, 40):
        return area.index_scope(index, code - 39, value) if value is not None else area.index_scope(index, code - 39)
    if code in (41, 42):
        area.index_scope(index, code - 41, None)
        return True
    if code == 46:
        return area.skip_unique(backwards=type(value) in NUMERIC_TYPES and value < 0)
    if code == 50:
        return area.keys_included
    if code == 53:
        return filter_optimization(area.filter_text, area.indexes)
    if index is not None:
        if code == 12:
            return area.index_descending(index, value)
        if code in (36, 37):
            return area.change_custom_key(index, adding=code == 36)
        if code == 45:
            return area.custom_tag(index, value)
    if code in (1, 2, 5, 7, 11, 13):
        return basic_order_info(area, code, index)
    return False


def basic_order_info(area, code, index):
    if index is None:
        return "" if code in (1, 2, 5, 7) else False if area.driver == "DBFCDX" else None
    if code == 1:  # DBOI_CONDITION
        return getattr(index, "condition", "")
    if code == 2:  # DBOI_EXPRESSION
        return "" if area.driver == "DBFMDX" else index.key.text
    if code == 5:  # DBOI_NAME
        return order_name(index)
    if code == 7:  # DBOI_BAGNAME
        return index.path.stem if area.driver in ("DBFCDX", "DBFNDX") else index.path.name
    if area.driver in ("DBFNDX", "DBFMDX"):
        return None
    if code == 11:  # DBOI_ISCOND
        return bool(getattr(index, "condition", ""))
    if code == 12:  # DBOI_ISDESC
        return area.index_descending(index)
    if code == 13:  # DBOI_UNIQUE
        return index.unique
    return None


def db_order_info(vm, operation=None, bag=None, selector=None, value=None):
    area = require_area(vm, "DBORDERINF")
    if area is None:
        return None
    if type(operation) not in NUMERIC_TYPES:
        return argument_error(vm, "DBORDERINF", 1033)
    code = int(operation) & 0xFFFF
    with area.consistent_view():
        path = (area.paths.location(bag, area.index_extension(), search=True)
                if isinstance(bag, str) and bag else None)
        if code == 8:  # DBOI_BAGEXT
            return area.index_extension()
        if code == 9:  # DBOI_ORDERCOUNT
            if area.driver in ("DBFNDX", "DBFMDX"):
                return None
            if area.driver == "DBFNTX" and isinstance(bag, str):
                # NTX bags contain one order. The driver uses its order selector
                # for this query without looking up the supplied filename.
                return int(bool(find_order(area, selector, None)))
            return sum(path is None or index.path == path for _, index in area.selectable_indexes())
        number = find_order(area, selector, path)
        index = area.indexes[number - 1] if number else None
        if code == 6:  # DBOI_NUMBER
            return next((position for position, (slot, _) in enumerate(area.selectable_indexes(), 1)
                         if slot == number), 0)
        if area.driver == "DBFCDX":
            return cdx_order_info(vm, area, code, index, value)
        if area.driver not in ("DBFNDX", "DBFMDX"):
            if code == 3:  # DBOI_POSITION
                return record_order_position(area, area.recno()) if area.index is not None else 0
            if code == 4:  # DBOI_RECNO
                return area.recno()
        if code == 10 and area.driver == "DBFNTX":  # DBOI_FILEHANDLE
            return index_file_handle(vm, area, index if index is not None else area.index)
        if area.driver == "DBFMDX" and code == 1000:
            return False
        return basic_order_info(area, code, index)


RDD_INFO_FUNCTIONS = {
    "DBINFO": db_info,
    "DBFIELDINFO": db_field_info,
    "DBFIELDINF": db_field_info,
    "DBRECORDINFO": db_record_info,
    "DBRECORDIN": db_record_info,
    "DBORDERINFO": db_order_info,
    "DBORDERINF": db_order_info,
}
