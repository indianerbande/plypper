"""The Clipper runtime's array constructors and operations."""

from functools import cmp_to_key


def checked_array(value):
    if not isinstance(value, list):
        raise ValueError("Expected an array")
    return value


def index_range(array, start, count):
    offset = max(0, (1 if start is None else int(start)) - 1)
    end = len(array) if count is None else min(len(array), offset + max(0, int(count)))
    return range(offset, end)


def new_array(_vm, *dimensions):
    if not dimensions or any(type(size) is not int or size < 0 for size in dimensions):
        raise ValueError("ARRAY requires nonnegative integer dimensions")

    def level(axis):
        size = dimensions[axis]
        if axis == len(dimensions) - 1:
            return [None] * size
        return [level(axis + 1) for _ in range(size)]

    return level(0)


def clone_array(_vm, source):
    checked_array(source)
    copies = {}

    def clone(value):
        if not isinstance(value, list):
            return value
        if id(value) not in copies:
            copies[id(value)] = result = []
            result.extend(clone(item) for item in value)
        return copies[id(value)]

    return clone(source)


def add(_vm, array, value):
    checked_array(array).append(value)
    return value


def resize(_vm, array, size):
    array = checked_array(array)
    if type(size) is not int or size < 0:
        raise ValueError("ASIZE requires a nonnegative integer length")
    if size < len(array):
        del array[size:]
    else:
        array.extend([None] * (size - len(array)))
    return array


def insert(_vm, array, index=1):
    array = checked_array(array)
    if 1 <= index <= len(array):
        array.insert(index - 1, None)
        array.pop()
    return array


def delete(_vm, array, index=1):
    array = checked_array(array)
    if 1 <= index <= len(array):
        array.pop(index - 1)
        array.append(None)
    return array


def fill(_vm, array, value, start=None, count=None):
    array = checked_array(array)
    for index in index_range(array, start, count):
        array[index] = value
    return array


def copy(_vm, source, target, start=None, count=None, destination=1):
    source, target = checked_array(source), checked_array(target)
    destination = max(0, (1 if destination is None else int(destination)) - 1)
    for index in index_range(source, start, count):
        if destination >= len(target):
            break
        target[destination] = source[index]
        destination += 1
    return target


def scan(vm, array, value, start=None, count=None):
    array = checked_array(array)
    is_block = vm.valtype(value) == "B"
    for index in index_range(array, start, count):
        if is_block:
            equal = vm.eval(value, array[index]) is True
        else:
            equal = vm.array_equal(array[index], value)
        if equal:
            return index + 1
    return 0


def evaluate(vm, array, block, start=None, count=None):
    array = checked_array(array)
    for index in index_range(array, start, count):
        vm.eval(block, array[index], index + 1)
    return array


def sort(vm, array, start=None, count=None, block=None):
    array = checked_array(array)
    positions = index_range(array, start, count)
    if block is None:
        key = lambda value: value.encode("cp437") if isinstance(value, str) else value
    else:
        def compare(left, right):
            if vm.eval(block, left, right) is True:
                return -1
            if vm.eval(block, right, left) is True:
                return 1
            return 0
        key = cmp_to_key(compare)
    array[positions.start:positions.stop] = sorted(array[positions.start:positions.stop], key=key)
    return array


ARRAY_FUNCTIONS = {
    "ATAIL": lambda vm, value=None: value[-1] if isinstance(value, list) and value else None,
    "ARRAY": new_array,
    "ACLONE": clone_array,
    "AADD": add,
    "ASIZE": resize,
    "AINS": insert,
    "ADEL": delete,
    "AFILL": fill,
    "ACOPY": copy,
    "ASCAN": scan,
    "AEVAL": evaluate,
    "ASORT": sort,
}
