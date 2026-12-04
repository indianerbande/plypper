"""BASECLS objects backed by the SuperClass dispatcher."""

from functools import partial

from .basecls_db import DB_CLASSES, DB_PARENTS
from .basecls_menu import MENU_CLASSES, MENU_FACTORIES, MENU_PARENTS, MENU_PROTECTED
from .basecls_mouse import MOUSE_FUNCTIONS
from .basecls_page import PAGE_CLASS, p_at_say, p_box, p_get_wind
from .basecls_settings import (
    COLOR_FIELDS, SET_FIELDS, as_array, color_apply, color_init, color_part, color_value,
    color_write, color_write_part, settings_get, settings_restore,
)
from .numeric import NUMERIC_TYPES
from .oop_system import argument


def create(vm, *_, name):
    classes = vm.superclasses
    definition = classes.definitions.get(name)
    if definition is None:
        fields, methods = BASE_CLASSES[name]
        parent = BASE_PARENTS.get(name)
        inherited = create(vm, name=parent) if parent else None
        classes.begin(name)
        if inherited is not None:
            classes.inherit(inherited)
        definition = classes.current
        definition.fields.update(fields)
        definition.message_names.update((field[:10], field) for field in fields if len(field) > 10)
        definition.setter_names.update((field[:9], field) for field in fields if len(field) > 9)
        for message, method in methods.items():
            classes.method_visibility("P" if message in MENU_PROTECTED.get(name, ()) else "E")
            classes.add_method(message, partial(method, vm))
        classes.finish(name)
    return classes.new_object(definition.handle)


def point_init(vm, obj, row=None, col=None, cargo=None, *_):
    obj.values.update(ROW=argument(row), COL=argument(col), CARGO=argument(cargo))
    return obj


def point_move(vm, obj, *_, field, step):
    value = obj.values[field]
    if type(value) not in NUMERIC_TYPES:
        replacement = vm.signal_error("++" if step > 0 else "--", 1086 if step > 0 else 1087, [value])
        obj.values[field] = replacement
    else:
        obj.values[field] = value + step
    return obj


def item_init(vm, obj, following=None, previous=None, value=None, *_):
    obj.values.update(NEXT=argument(following), PREVIOUS=argument(previous), VALUE=argument(value))
    return obj


def singly_init(vm, obj, value=None, *_):
    node = [argument(value), None]
    obj.values.update(START=node, FINISH=node, CURRENT=node)
    return obj


def singly_append(vm, obj, value=None, *_):
    slots = obj.values
    tail = slots["FINISH"]
    if tail is None:
        return singly_init(vm, obj, value)
    node = [argument(value), None]
    tail[1] = slots["FINISH"] = node
    return obj


def singly_add(vm, obj, value=None, *_):
    slots = obj.values
    current = slots["CURRENT"]
    if current is None or current is slots["FINISH"]:
        return singly_append(vm, obj, value)
    current[1] = [argument(value), current[1]]
    return obj


def singly_insert(vm, obj, value=None, *_):
    if obj.values["START"] is None:
        return singly_init(vm, obj, value)
    obj.values["START"] = [argument(value), obj.values["START"]]
    return obj


def seek(vm, obj, *_, end):
    obj.values["CURRENT"] = obj.values[end]
    return obj


def singly_next(vm, obj, *_):
    node = obj.values["CURRENT"]
    if node is not None and node[1] is not None:
        obj.values["CURRENT"] = node[1]
    return obj


def singly_value(vm, obj, *_):
    node = obj.values["CURRENT"]
    return node[0] if node is not None else None


def singly_del_next(vm, obj, *_):
    slots = obj.values
    node = slots["CURRENT"]
    if node is not None and node[1] is not None:
        if node[1] is slots["FINISH"]:
            slots["FINISH"] = node
        node[1] = node[1][1]
    return obj


def singly_del_head(vm, obj, *_):
    slots = obj.values
    old = slots["START"]
    if old is not None:
        slots["START"] = old[1]
        if slots["FINISH"] is old:
            slots["FINISH"] = None
        if slots["CURRENT"] is old:
            slots["CURRENT"] = old[1]
    return obj


def singly_display(vm, obj, *_):
    node = obj.values["START"]
    while node is not None:
        vm.qout(node[0])
        if node is obj.values["CURRENT"]:
            vm.qqout(" --- ")
        node = node[1]
    return obj


def wrapper_init(vm, obj, value=None, *_):
    obj.values["LIST"] = singly_init(vm, create(vm, name="SLIST"), value)
    return obj


def wrapper_add(vm, obj, value=None, *_, insert):
    action = "INSERT" if insert else "APPEND"
    linked = obj.values["LIST"]
    vm.get_member(linked, action, [value])
    if insert:
        vm.get_member(linked, "HEAD", [])
    return obj


def wrapper_value(vm, obj, *_):
    return vm.get_member(obj.values["LIST"], "VALUE", [])


def wrapper_remove(vm, obj, *_):
    value = wrapper_value(vm, obj)
    vm.get_member(obj.values["LIST"], "DELHEAD", [])
    return value


def wrapper_display(vm, obj, *_):
    vm.get_member(obj.values["LIST"], "DISPLAY", [])
    return obj


def doubly_init(vm, obj, *_):
    obj.values.update(FIRST=None, LAST=None, CURRENT=None, ITEMCOUNT=0)
    return obj


def doubly_insert(vm, obj, value=None, *_, after):
    slots = obj.values
    current = slots["CURRENT"]
    if slots["ITEMCOUNT"] is None:
        vm.signal_error("==", 1070, [None, 0])
        return obj
    if current is None:
        node = item_init(vm, create(vm, name="LISTITEM"), None, None, value)
        slots.update(FIRST=node, LAST=node, CURRENT=node)
    else:
        previous = current if after else current.values["PREVIOUS"]
        following = current.values["NEXT"] if after else current
        node = item_init(vm, create(vm, name="LISTITEM"), following, previous, value)
        if previous is None:
            slots["FIRST"] = node
        else:
            previous.values["NEXT"] = node
        if following is None:
            slots["LAST"] = node
        else:
            following.values["PREVIOUS"] = node
    slots["ITEMCOUNT"] += 1
    return obj


def doubly_skip(vm, obj, count=None, *_):
    count = argument(count)
    count = 1 if count is None else count
    if type(count) not in NUMERIC_TYPES:
        return vm.signal_error(">", 1075, [count, 0])
    step = 1 if count > 0 else -1
    direction = "NEXT" if step > 0 else "PREVIOUS"
    moved = 0
    for _ in range(abs(int(count))):
        node = obj.values["CURRENT"]
        target = vm.get_member(node, direction)
        if target is None:
            break
        obj.values["CURRENT"] = target
        moved += step
    return moved


def doubly_value(vm, obj, *_):
    node = obj.values["CURRENT"]
    return node.values["VALUE"] if node is not None else None


def doubly_set_value(vm, obj, value=None, *_):
    node = obj.values["CURRENT"]
    if node is not None:
        node.values["VALUE"] = argument(value)
    return obj


def doubly_delete(vm, obj, *_):
    slots = obj.values
    node = slots["CURRENT"]
    if node is None:
        return obj
    following, previous = node.values["NEXT"], node.values["PREVIOUS"]
    if previous is None:
        slots["FIRST"] = following
    else:
        previous.values["NEXT"] = following
    if following is None:
        slots["LAST"] = previous
    else:
        following.values["PREVIOUS"] = previous
    slots["CURRENT"] = following if following is not None else previous
    slots["ITEMCOUNT"] -= 1
    return obj


def doubly_display(vm, obj, *_):
    node = obj.values["FIRST"]
    while node is not None:
        vm.qout(node.values["VALUE"])
        if node is obj.values["CURRENT"]:
            vm.qqout("--- current ---")
        node = node.values["NEXT"]
    return obj


def dictionary_init(vm, obj, size=None, *_):
    size = argument(size)
    obj.values["DATA"] = [[] for _ in range(31 if size is None else int(size))]
    return obj


def dictionary_bucket(vm, obj, key):
    buckets = obj.values["DATA"]
    if not isinstance(key, str):
        return vm.signal_error("+", 1081, [key, "    "])
    encoded = key.encode("cp437")
    first = int.from_bytes((encoded + b"    ")[:4], "little", signed=True)
    last = int.from_bytes((b"    " + encoded)[-4:], "little", signed=True)
    residue = vm.apply_binary("MODULO", abs(first + last), len(buckets))
    return buckets[int(residue)]


def dictionary_find(vm, bucket, key):
    return next((i for i, pair in enumerate(bucket) if vm.array_equal(pair[0], key)), None)


def dictionary_put_pair(vm, obj, pair=None, *_):
    pair = argument(pair)
    key = vm.array_get(pair, 1)
    bucket = dictionary_bucket(vm, obj, key)
    index = dictionary_find(vm, bucket, key)
    if index is None:
        bucket.append(pair)
    else:
        bucket[index] = pair
    return obj


def dictionary_put(vm, obj, key=None, value=None, *_):
    return dictionary_put_pair(vm, obj, [argument(key), argument(value)])


def dictionary_remove(vm, obj, key=None, *_):
    key = argument(key)
    bucket = dictionary_bucket(vm, obj, key)
    index = dictionary_find(vm, bucket, key)
    if index is not None:
        del bucket[index]
    return obj


def dictionary_eval(vm, obj, block=None, *_):
    block = argument(block)
    for bucket in obj.values["DATA"]:
        for pair in bucket:
            vm.eval(block, pair)
    return obj


def image_init(vm, obj, top=None, left=None, bottom=None, right=None, *_):
    top, left, bottom, right = map(argument, (top, left, bottom, right))
    obj.values.update(T=top, L=left, B=bottom, R=right,
                      DATA=vm.invoke("SAVESCREEN", [top, left, bottom, right]))
    return obj


def image_display(vm, obj, *_):
    vm.invoke("RESTSCREEN", [obj.values[field] for field in ("T", "L", "B", "R", "DATA")])
    return obj


def image_extent(vm, obj, *_, start, end):
    return vm.apply_binary("SUBTRACT", obj.values[end], obj.values[start])


def image_position(vm, obj, top=None, left=None, *_):
    top, left = argument(top), argument(left)
    bottom = vm.apply_binary("ADD", top, image_extent(vm, obj, start="T", end="B"))
    right = vm.apply_binary("ADD", left, image_extent(vm, obj, start="L", end="R"))
    if 0 <= top <= bottom <= vm.invoke("MAXROW", []) and 0 <= left <= right <= vm.invoke("MAXCOL", []):
        obj.values.update(T=top, L=left, B=bottom, R=right)
    return obj


def image_move(vm, obj, *_, vertical=0, horizontal=0):
    top, left = obj.values["T"], obj.values["L"]
    return image_position(vm, obj, top + vertical, left + horizontal)


def image_align(vm, obj, *_, edge):
    top, left = obj.values["T"], obj.values["L"]
    if edge in ("TOP", "BOTTOM", "CENTRE"):
        end = vm.invoke("MAXROW", []) - image_extent(vm, obj, start="T", end="B")
        top = {"TOP": 0, "BOTTOM": end, "CENTRE": end // 2}[edge]
    if edge in ("HOME", "END", "CENTRE"):
        end = vm.invoke("MAXCOL", []) - image_extent(vm, obj, start="L", end="R")
        left = {"HOME": 0, "END": end, "CENTRE": end // 2}[edge]
    return image_position(vm, obj, top, left)


def create_color(vm, value=None, *_):
    return color_init(vm, create(vm, name="COLOR"), value)


def create_settings(vm, *_):
    return settings_get(vm, create(vm, name="SYSTEMSETT"))


def reject_application_class(vm, *_):
    from .runtime import ClipperError

    # Archive classes are constructed directly. The internal maker rejects application classes.
    error = ClipperError(DESCRIPTION="Invalid ClassName/Password Buy SuperClass for your Own Classes")
    vm.eval(vm.error_handler, error)


BASE_PARENTS = {**MENU_PARENTS, **DB_PARENTS}
BASE_CLASSES = {
    **MENU_CLASSES,
    **DB_CLASSES,
    "PAGE": PAGE_CLASS,
    "PT": ({"ROW": "R", "COL": "R", "CARGO": "E"}, {
        "INIT": point_init,
        "UP": partial(point_move, field="ROW", step=-1),
        "DOWN": partial(point_move, field="ROW", step=1),
        "LEFT": partial(point_move, field="COL", step=-1),
        "RIGHT": partial(point_move, field="COL", step=1),
    }),
    "LISTITEM": (dict.fromkeys(("VALUE", "NEXT", "PREVIOUS"), "E"), {"INIT": item_init}),
    "SLIST": (dict.fromkeys(("START", "FINISH", "CURRENT"), "P"), {
        "INIT": singly_init, "APPEND": singly_append, "ADD": singly_add, "INSERT": singly_insert,
        "HEAD": partial(seek, end="START"), "TAIL": partial(seek, end="FINISH"),
        "NEXT": singly_next, "VALUE": singly_value, "DELHEAD": singly_del_head, "DELNEXT": singly_del_next,
        "DISPLAY": singly_display,
    }),
    "DLIST": ({"FIRST": "P", "LAST": "P", "CURRENT": "P", "ITEMCOUNT": "R"}, {
        "INIT": doubly_init, "ADDAFTER": partial(doubly_insert, after=True),
        "ADDBEFORE": partial(doubly_insert, after=False), "GOTOP": partial(seek, end="FIRST"),
        "GOBOTTOM": partial(seek, end="LAST"), "SKIP": doubly_skip,
        "VALUE": doubly_value, "_VALUE": doubly_set_value, "DELETE": doubly_delete, "DISPLAY": doubly_display,
    }),
    "STACK": ({"LIST": "P"}, {
        "INIT": wrapper_init, "PUSH": partial(wrapper_add, insert=True), "PULL": wrapper_remove,
        "VALUE": wrapper_value, "DISPLAY": wrapper_display,
    }),
    "QUEUE": ({"LIST": "P"}, {
        "INIT": wrapper_init, "ADD": partial(wrapper_add, insert=False), "NEXT": wrapper_remove,
        "VALUE": wrapper_value, "DISPLAY": wrapper_display,
    }),
    "IMAGE": (dict.fromkeys(("T", "L", "B", "R", "DATA"), "P"), {
        "INIT": image_init, "DISPLAY": image_display, "SETPOS": image_position,
        "WIDTH": partial(image_extent, start="L", end="R"),
        "HEIGHT": partial(image_extent, start="T", end="B"),
        "UP": partial(image_move, vertical=-1), "DOWN": partial(image_move, vertical=1),
        "LEFT": partial(image_move, horizontal=-1), "RIGHT": partial(image_move, horizontal=1),
        **{edge: partial(image_align, edge=edge) for edge in ("TOP", "BOTTOM", "HOME", "END", "CENTRE")},
        "CENTER": partial(image_align, edge="CENTRE"),
    }),
    "COLOR": ({"COLORSTORE": "P"}, {
        "INIT": color_init, "SET": color_apply, "COLOR": color_value, "_COLOR": color_write,
        **{field: partial(color_part, index=i) for i, field in enumerate(COLOR_FIELDS)},
        **{"_" + field: partial(color_write_part, index=i) for i, field in enumerate(COLOR_FIELDS)},
    }),
    "SYSTEMSETT": (dict.fromkeys(SET_FIELDS, "E"), {
        "GETSETUP": settings_get, "RESTORESETUP": settings_restore,
    }),
    "DICTIONARY": ({"DATA": "P"}, {
        "INIT": dictionary_init, "PUT": dictionary_put, "PUTPAIR": dictionary_put_pair,
        "REMOVE": dictionary_remove, "EVAL": dictionary_eval,
    }),
}
BASECLS_FUNCTIONS = {
    **MENU_FACTORIES,
    **MOUSE_FUNCTIONS,
    **{name: partial(create, name=name) for name in BASE_CLASSES},
    "BASECLASSD": reject_application_class,
    "COLORNEW": create_color, "SETNEW": create_settings, "ASARRAY": as_array,
    "P_ATSAY": p_at_say, "P_BOX": p_box, "P_GETWIND": p_get_wind,
}


# These archive modules include the DOS mouse startup marker.
BASECLS_MOUSE_LINKS = BASE_CLASSES.keys() | MENU_FACTORIES.keys() | {
    "BASECLASSD", "CHYDALE_MO", "COLORNEW", "ASARRAY", "SETNEW", "P_ATSAY", "P_BOX", "P_GETWIND",
}
