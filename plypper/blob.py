"""CA-Clipper BLOB field, file and root operations."""

from functools import partial

from .blob_values import decode_value, encode_value
from .memo import FPT_TEXT, FptMemoFile
from .numeric import NUMERIC_TYPES
from .storage import atomic_write


def area_memo(vm, *, direct=False):
    area = vm.work_areas.current
    memo = area.table.memo if area.table is not None else None
    if isinstance(memo, FptMemoFile) and (not direct or memo.flex or area.driver == "DBFCDX"):
        return area
    vm.signal_error("", 0, description="Operation not supported", gencode=30,
                    subsystem=area.requested_driver, substitute=False, default=True)
    return None


def writable(vm, area):
    if not area.read_only:
        return True
    vm.signal_error("", 1025, description="Write not allowed", gencode=39,
                    subsystem=area.requested_driver, substitute=False, default=True)
    return False


def blob_field(vm, area, number):
    number = vm.field_number(area, number)
    return number if number and area.table.field(number).kind == "M" else 0


def read_source(vm, area, name):
    if not isinstance(name, str) or not name:
        return None
    while True:
        path = vm.work_areas.paths.location(name, "", search=True)
        try:
            return path.read_bytes()
        except OSError as error:
            response = vm.signal_error("", 0, description="Open error", gencode=21,
                                       subsystem=area.requested_driver, filename=name.upper(),
                                       oscode=error.errno or 0, substitute=False, default=True, retry=True)
            if response is not True:
                return None


def write_target(vm, area, name, mode, payload):
    if not isinstance(name, str) or not name or type(mode) not in NUMERIC_TYPES or mode not in (0, 1):
        return False
    if payload is None:
        return True
    path = vm.work_areas.paths.location(name, "")
    for opened in vm.work_areas.areas.values():
        table = opened.table
        if table is not None and (path == table.path or table.memo is not None and path == table.memo.path
                                  or any(path == index.path for index in opened.indexes)):
            return False
    try:
        if mode == 1:
            try:
                # The DOS driver starts append one byte before the old EOF.
                payload = path.read_bytes()[:-1] + payload
            except FileNotFoundError:
                pass
        atomic_write(path, payload)
    except OSError as error:
        vm.signal_error("", 0, description="Create error", gencode=20,
                        subsystem=area.requested_driver, filename=name.upper(), oscode=error.errno or 0,
                        substitute=False, default=True)
        return False
    return True


def import_field(vm, number=None, name=None):
    area = area_memo(vm)
    if area is None:
        return False
    number = blob_field(vm, area, number)
    if not number or not isinstance(name, str) or not name or not writable(vm, area):
        return False
    with area.consistent_view():
        if not area.has_record():
            return False
        if not area.locks.can_write(area.recno()):
            vm.signal_error("", 1022, description="Record not locked", gencode=38,
                            subsystem=area.requested_driver, substitute=False, default=True)
            return False
        payload = read_source(vm, area, name)
        if payload is not None:
            area.field_put(number, payload)
    return True


def export_field(vm, number=None, name=None, mode=0):
    area = area_memo(vm)
    if area is None:
        return False
    number = blob_field(vm, area, number)
    if not number:
        return False
    with area.consistent_view():
        memo = area.table.memo
        pointer = area.blob_pointer(number)
        payload = memo.blob_bytes(pointer) if pointer else None
    return write_target(vm, area, name, mode, payload)


def position(number):
    return int(number) if type(number) in NUMERIC_TYPES else 0


def read_value(memo, pointer, start=None, count=None):
    if not pointer:
        return None
    kind, data = memo.entry(pointer)
    if kind in (0, FPT_TEXT) and (start is not None or count is not None):
        offset = max(0, position(start) - 1)
        size = position(count)
        data = data[offset:offset + size] if size > 0 else data[offset:]
    return decode_value(kind, data)


def direct_import(vm, old=None, name=None):
    area = area_memo(vm, direct=True)
    if area is None or not writable(vm, area):
        return 0
    payload = read_source(vm, area, name)
    return area.append_blob(FPT_TEXT, payload) if payload else 0


def direct_export(vm, pointer=None, name=None, mode=0):
    area = area_memo(vm, direct=True)
    if area is None:
        return False
    pointer = position(pointer)
    with area.consistent_view():
        payload = area.table.memo.blob_bytes(pointer) if pointer else None
    return write_target(vm, area, name, mode, payload)


def direct_get(vm, pointer=None, start=None, count=None):
    area = area_memo(vm, direct=True)
    if area is None:
        return None
    with area.consistent_view():
        return read_value(area.table.memo, position(pointer), start, count)


def direct_put(vm, *args):
    area = area_memo(vm, direct=True)
    if area is None or not args or not writable(vm, area):
        return 0
    kind, payload = encode_value(args[-1])
    return area.append_blob(kind, payload) if payload or kind != FPT_TEXT else 0


def root_get(vm):
    area = area_memo(vm, direct=True)
    if area is None:
        return None
    with area.consistent_view():
        memo = area.table.memo
        return read_value(memo, memo.root_pointer) if memo.flex else None


def root_put(vm, value):
    area = area_memo(vm, direct=True)
    if area is None or not area.table.memo.flex or not writable(vm, area):
        return False
    held = area.blob_root_lease is not None
    if not area.lock_blob_root():
        return False
    try:
        kind, payload = encode_value(value)
        area.append_blob(kind, payload, root=True)
        return True
    finally:
        if not held:
            area.unlock_blob_root()


def root_lock(vm, *, lock):
    area = area_memo(vm, direct=True)
    if area is None:
        return False
    return area.lock_blob_root() if lock else area.unlock_blob_root()


def db_info(vm, operation=None, value=None):
    function = DB_INFO.get(position(operation))
    if function is not None:
        if isinstance(value, list):
            return function(vm, *value)
        return function(vm) if value is None else function(vm, value)
    if operation in (209, 210):
        area = area_memo(vm, direct=True)
        if area is not None:
            with area.consistent_view():
                pointer = position(value)
                if pointer:
                    kind, data = area.table.memo.entry(pointer)
                    return len(data) if operation == 209 else vm.valtype(decode_value(kind, data))
        return 0 if operation == 209 else "U"
    return None


def db_field_info(vm, operation=None, number=None, value=None):
    if operation not in (201, 202, 203, 204, 205):
        return None
    area = area_memo(vm)
    if area is None:
        return None
    number = blob_field(vm, area, number)
    if not number:
        return None
    with area.consistent_view():
        pointer = area.blob_pointer(number)
        memo = area.table.memo
        if operation == 204:
            return pointer
        if operation == 203:
            return pointer * memo.block_size
        if operation == 201:
            return read_value(memo, pointer, *(value or ())) if pointer else ""
        if not pointer:
            return 0 if operation == 202 else "U"
        kind, data = memo.entry(pointer)
        return len(data) if operation == 202 else vm.valtype(decode_value(kind, data))


def field_get(vm, number=None, start=None, count=None):
    return db_field_info(vm, 201, number, (start, count))


DB_INFO = {
    201: direct_export,
    202: direct_get,
    203: direct_import,
    204: direct_put,
    205: root_get,
    206: root_put,
    207: partial(root_lock, lock=True),
    208: partial(root_lock, lock=False),
}

BLOB_FUNCTIONS = {
    "BLOBIMPORT": import_field,
    "DBFILEPUT": import_field,
    "BLOBEXPORT": export_field,
    "DBFILEGET": export_field,
    "BLOBGET": field_get,
    "BLOBDIRECTEXPORT": direct_export,
    "BLOBDIRECTGET": direct_get,
    "BLOBDIRECTIMPORT": direct_import,
    "BLOBDIRECTPUT": direct_put,
    "BLOBROOTGET": root_get,
    "BLOBROOTPUT": root_put,
    "BLOBROOTDELETE": lambda vm: root_put(vm, ""),
    "BLOBROOTLOCK": DB_INFO[207],
    "BLOBROOTUNLOCK": DB_INFO[208],
    "DBINFO": db_info,
    "DBFIELDINFO": db_field_info,
}
