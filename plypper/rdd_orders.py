"""Public CA-Clipper order and legacy RDD functions."""

from itertools import islice

from .database import OrderCondition
from .numeric import NUMERIC_TYPES
from .rdd_info import argument_error, db_order_info, find_order, order_name, require_area


def db_set_driver(vm, driver=None):
    areas = vm.work_areas
    previous = areas.default_driver
    if isinstance(driver, str) and driver:
        driver = driver.upper()
        if driver not in areas.rdd_registry.drivers:
            return argument_error(vm, "DBSETDRIVE", 1015)
        areas.default_driver = driver
    return previous


def rdd_name(vm, selector=None):
    areas = vm.work_areas
    number = areas.selected
    if type(selector) in NUMERIC_TYPES and int(selector) in areas.areas:
        requested = int(selector)
        if areas.areas[requested].table is not None:
            number = requested
    elif isinstance(selector, str):
        number = areas.select(selector) or number
    return areas.areas[number].driver_name() if number in areas.areas else ""


def order_extension(vm):
    area = vm.work_areas.current
    extension = area.index_extension() if area.table is not None else vm.work_areas.index_extension()
    return extension or None


def order_lookup(area, selector, bag):
    path = (area.paths.location(bag, area.index_extension(), search=True)
            if isinstance(bag, str) and bag else None)
    if path is not None and selector in (None, "", 0):
        if area.index is not None and area.index.path == path:
            return area.order
        return next((i for i, index in area.selectable_indexes() if index.path == path), 0)
    return find_order(area, selector, path)


def order_label(vm, selector=None, bag=None):
    area = require_area(vm, "ORDNAME")
    if area is not None:
        with area.consistent_view():
            number = order_lookup(area, selector, bag)
            return order_name(area.indexes[number - 1]) if number else ""
    return ""


def order_ordinal(vm, selector=None, bag=None):
    area = require_area(vm, "ORDNUMBER")
    if area is not None:
        with area.consistent_view():
            slot = order_lookup(area, selector, bag)
            return next((number for number, (i, _) in enumerate(area.selectable_indexes(), 1) if i == slot), 0)
    return 0


def order_bag(vm, selector=None, bag=None):
    area = require_area(vm, "ORDBAGNAME")
    if area is not None:
        with area.consistent_view():
            number = order_lookup(area, selector, bag)
            index = area.indexes[number - 1] if number else area.index if area.driver == "DBFNTX" else None
            if index is not None:
                return index.path.stem if area.driver in ("DBFCDX", "DBFNDX") else index.path.name
    return ""


def order_expression(vm, selector=None, bag=None):
    area = require_area(vm, "ORDKEY")
    if area is not None:
        with area.consistent_view():
            number = order_lookup(area, selector, bag)
            index = area.indexes[number - 1] if number else area.index if area.driver == "DBFNTX" else None
            if index is not None:
                return index.key.text
    return ""


def order_focus(vm, selector=None, bag=None):
    area = require_area(vm, "ORDSETFOCU")
    if area is None:
        return None
    with area.consistent_view():
        previous = order_name(area.index) if area.index is not None else ""
        if isinstance(selector, str) or type(selector) in NUMERIC_TYPES:
            number = order_lookup(area, selector, bag)
            clear = selector in (0, "") or area.driver == "DBFCDX"
            if clear or number:
                area.focus_order(0 if selector in (0, "") else number)
        return previous


def order_key_position(vm, selector=None, bag=None):
    area = require_area(vm, "DBORDERINF")
    if area is None:
        return None
    if area.driver != "DBFNTX":
        return db_order_info(vm, 3, bag, selector)
    with area.consistent_view():
        number = order_lookup(area, selector, bag)
        if not number:
            return 0
        recno = area.recno()
        return next((ordinal for ordinal, (_, record) in enumerate(area.indexes[number - 1].entries, 1)
                     if record == recno), 0)


def order_key_goto(vm, number=None):
    area = require_area(vm, "DBGOTOP")
    if area is None:
        return None
    if type(number) not in NUMERIC_TYPES:
        return argument_error(vm, "ORDKEYGOTO", 1003)
    with area.consistent_view():
        end = area.record_count()
        offset = min(end, max(0, int(number) - 1))
        position = next(islice(area.index_positions(area.index, visible=area.driver == "DBFCDX"),
                              offset, None), end)
        area.move_to(position)
    return True


def order_skip_unique(vm, direction=None):
    area = require_area(vm, "DBORDERINF")
    if area is not None and area.driver == "DBFCDX":
        return db_order_info(vm, 46, None, None, direction)
    return direction if area is not None and area.driver in ("DBFNDX", "DBFMDX") else None



def order_descend(vm, selector=None, bag=None, descending=None):
    area = require_area(vm, "DBORDERINF")
    if area is None:
        return None
    if area.driver in ("DBFNDX", "DBFMDX"):
        return descending
    return db_order_info(vm, 12, bag, selector, descending)


def order_list_add(vm, bag=None, tag=None):
    area = require_area(vm, "ORDLISTADD")
    if area is None:
        return None
    if not isinstance(bag, str) or not bag:
        return argument_error(vm, "ORDLISTADD", 1003)
    while True:
        try:
            index = area.add_order_bag(bag, tag)
            return vm.index_expression_block(index.key.text) if index is not None else None
        except FileNotFoundError:
            extension = area.index_extension()
            path = area.paths.location(bag, extension, search=True)
            if not vm.db_file_error(bag, path, extension, 1003):
                return None


def order_list_clear(vm):
    area = require_area(vm, "ORDLISTCLE")
    if area is not None:
        area.clear_index()


def order_list_rebuild(vm):
    area = require_area(vm, "ORDLISTREB")
    if area is not None:
        state = area.take_order_condition()
        area.reindex(state.progress, state.every)
        if area.indexes:
            return area.last_order_value(area.indexes[-1])



def order_condition_set(vm, text=None, predicate=None, all_records=False, stop=None, progress=None, every=None,
                        start=None, count=None, record=None, rest=False, descending=False, additive=False,
                        current=False, custom=False, no_optimize=False):
    area = vm.work_areas.current
    if area.table is None:
        return None
    area.pending_order_condition = OrderCondition(
        text=text if isinstance(text, str) else "", predicate=predicate, all_records=all_records is True,
        stop=stop, progress=progress, every=int(every) if type(every) in NUMERIC_TYPES else 1,
        start=int(start) if type(start) in NUMERIC_TYPES and start > 0 else None,
        count=int(count) if type(count) in NUMERIC_TYPES and count > 0 else None,
        record=int(record) if type(record) in NUMERIC_TYPES and record > 0 else None,
        rest=rest is True, descending=descending is True, additive=additive is True, current=current is True,
    )


def order_create(vm, bag=None, tag=None, expression=None, block=None, unique=None):
    area = require_area(vm, "ORDCREATE")
    if area is None:
        return None
    if not isinstance(expression, str) or not expression or not (bag or tag):
        return argument_error(vm, "ORDCREATE", 1003)
    if area.driver in ("DBFCDX", "DBFMDX") and not tag:
        tag = area.paths.location(bag, area.index_extension()).stem
    return area.create_order(bag, tag, expression, block, unique)


ORDER_FUNCTIONS = {
    "DBSETDRIVER": db_set_driver,
    "DBFONLY": lambda vm: None,
    "RDDNAME": rdd_name,
    "ORDBAGEXT": order_extension,
    "ORDBAGNAME": order_bag,
    "ORDCONDSET": order_condition_set,
    "ORDCREATE": order_create,
    "ORDFOR": lambda vm, order=None, bag=None: db_order_info(vm, 1, bag, order),
    "ORDISUNIQUE": lambda vm, order=None, bag=None: db_order_info(vm, 13, bag, order),
    "ORDNAME": order_label,
    "ORDNUMBER": order_ordinal,
    "ORDKEY": order_expression,
    "ORDKEYNO": order_key_position,
    "ORDKEYCOUNT": lambda vm, order=None, bag=None: db_order_info(vm, 26, bag, order),
    "ORDKEYVAL": lambda vm: db_order_info(vm, 38),
    "ORDKEYGOTO": order_key_goto,
    "ORDKEYADD": lambda vm, order=None, bag=None, value=None: db_order_info(vm, 36, bag, order, value),
    "ORDKEYDEL": lambda vm, order=None, bag=None, value=None: db_order_info(vm, 37, bag, order, value),
    "ORDSKIPUNIQUE": order_skip_unique,
    "ORDDESCEND": order_descend,
    "ORDSETFOCUS": order_focus,
    "ORDLISTADD": order_list_add,
    "ORDLISTCLEAR": order_list_clear,
    "ORDLISTREBUILD": order_list_rebuild,
    "ORDLISTREBUI": order_list_rebuild,
}
ORDER_FUNCTIONS.update({name[:10]: function for name, function in tuple(ORDER_FUNCTIONS.items()) if len(name) > 10})
