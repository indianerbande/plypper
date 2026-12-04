"""BASECLS text pages and the three character-buffer operators."""

from functools import partial

from .oop_system import argument
from .storage import FilePaths


DEFAULT_FRAME = "╔═╗║╝═╚║"


def write_at(buffer, height, width, row, col, text):
    if not 0 <= row < height or not 0 <= col < width:
        return buffer
    start = row * width + col
    text = text[:width - col]
    return buffer[:start] + text + buffer[start + len(text):]


def draw_box(buffer, height, width, top, left, bottom, right, frame):
    if not (0 <= top <= bottom < height and 0 <= left <= right < width) or not frame:
        return buffer
    frame = frame.ljust(8, frame[-1])
    across = max(0, right - left - 1)
    if top == bottom:
        return write_at(buffer, height, width, top, left, frame[1] * (across + 2))
    if left == right:
        for row in range(top, bottom + 1):
            buffer = write_at(buffer, height, width, row, left, frame[3])
        return buffer
    buffer = write_at(buffer, height, width, top, left, frame[0] + frame[1] * across + frame[2])
    for row in range(top + 1, bottom):
        if len(frame) > 8:
            buffer = write_at(buffer, height, width, row, left, frame[7] + frame[8] * across + frame[3])
        else:
            buffer = write_at(buffer, height, width, row, left, frame[7])
            buffer = write_at(buffer, height, width, row, right, frame[3])
    return write_at(buffer, height, width, bottom, left, frame[6] + frame[5] * across + frame[4])


def window(buffer, width, top, left, bottom, right):
    return "".join(buffer[row * width + left:row * width + right] for row in range(top, bottom))


def p_at_say(vm, target, height, width, row, col, text):
    result = write_at(argument(target), *map(argument, (height, width, row, col, text)))
    if hasattr(target, "assign"):
        target.assign(result)


def p_box(vm, target, height, width, top, left, bottom, right, frame):
    result = draw_box(argument(target), *map(argument, (height, width, top, left, bottom, right, frame)))
    if hasattr(target, "assign"):
        target.assign(result)


def p_get_wind(vm, source, height, width, target, top, left, bottom, right):
    source, height, width, top, left, bottom, right = map(argument, (source, height, width, top, left, bottom, right))
    if hasattr(target, "assign") and 0 <= top <= bottom <= height and 0 <= left <= right <= width:
        result = window(source, width, top, left, bottom, right)
        original = argument(target)
        target.assign(result[:len(original)] + original[len(result):])


def page_open(vm, obj, name=None, append=None, *_):
    name = argument(name)
    if not isinstance(name, str) or not name:
        return
    path = FilePaths.native(name)
    handle = vm.files.open(path, 2) if argument(append) else -1
    if handle < 0:
        handle = vm.files.create(path)
    if handle >= 0:
        obj.values["HDEST"] = handle
        vm.files.seek(handle, 0, 2)


def page_init(vm, obj, width=None, height=None, *_):
    width, height = argument(width), argument(height)
    if width is not None and height is not None and 0 <= width * height <= 65536:
        blank = " " * (width * height)
        obj.values.update(CBLANK=blank, CCURRENT=blank, NROW=0, NCOL=0, NWIDTH=width, NHEIGHT=height, USEFF=True)
        page_open(vm, obj, "PRN:")
    return obj


def page_at_say(vm, obj, row=None, col=None, value=None, picture=None, *_):
    row, col, value, picture = map(argument, (row, col, value, picture))
    text = vm.display_value(value) if picture is None else vm.transform(value, picture)
    slots = obj.values
    height, width = slots["NHEIGHT"], slots["NWIDTH"]
    if 0 <= row <= height and 0 <= col <= width:
        slots["CCURRENT"] = write_at(slots["CCURRENT"], height, width, row, col, text)
        slots.update(NROW=row, NCOL=min(width, col + len(text)))


def page_qout(vm, obj, value=None, *_, newline):
    slots = obj.values
    if newline:
        slots.update(NROW=min(slots["NHEIGHT"], slots["NROW"] + 1), NCOL=0)
    page_at_say(vm, obj, slots["NROW"], slots["NCOL"], value)


def page_box(vm, obj, top=None, left=None, bottom=None, right=None, frame=None, *_, mode):
    top, left, bottom, right, frame = map(argument, (top, left, bottom, right, frame))
    if mode == "clear":
        frame = " " * 9
    elif mode == "fill" and frame:
        frame = frame[0] * 9
    elif frame is None:
        frame = DEFAULT_FRAME
    slots = obj.values
    height, width = slots["NHEIGHT"], slots["NWIDTH"]
    if 0 <= top <= bottom < height and 0 <= left <= right < width:
        slots["CCURRENT"] = draw_box(slots["CCURRENT"], height, width, top, left, bottom, right, frame)
        slots.update(NROW=min(height, top + 1), NCOL=min(width, left + 1))


def page_reset(vm, obj, *_, saved):
    slots = obj.values
    text = slots["CBLANK"] if saved else " " * (slots["NHEIGHT"] * slots["NWIDTH"])
    slots.update(CCURRENT=text, NROW=0, NCOL=0)


def page_save(vm, obj, *_):
    obj.values["CBLANK"] = obj.values["CCURRENT"]


def page_copy(vm, obj, top=None, left=None, bottom=None, right=None, *_):
    top, left, bottom, right = map(argument, (top, left, bottom, right))
    slots = obj.values
    if 0 <= top <= bottom <= slots["NHEIGHT"] and 0 <= left <= right <= slots["NWIDTH"]:
        return window(slots["CCURRENT"], slots["NWIDTH"], top, left, bottom, right)


def page_print(vm, obj, *_):
    slots = obj.values
    handle, width, buffer = slots["HDEST"], slots["NWIDTH"], slots["CCURRENT"]
    for row in range(slots["NHEIGHT"]):
        line = buffer[row * width:(row + 1) * width].rstrip(" ")
        vm.files.write(handle, line + "\r\n")
    if slots["USEFF"]:
        vm.files.write(handle, "\f")


def page_close(vm, obj, *_):
    vm.files.close(obj.values["HDEST"])


PAGE_CLASS = (
    {"CBLANK": "P", "CCURRENT": "P", **dict.fromkeys(("NROW", "NCOL", "NWIDTH", "NHEIGHT", "USEFF", "HDEST"), "E")},
    {
        "INIT": page_init, "ATSAY": page_at_say,
        "QOUT": partial(page_qout, newline=True), "QQOUT": partial(page_qout, newline=False),
        "BOXDRAW": partial(page_box, mode="draw"), "BOXFILL": partial(page_box, mode="fill"),
        "BOXCLEAR": partial(page_box, mode="clear"), "CURR2BLANK": page_save,
        "CLEAR2BLANK": partial(page_reset, saved=True), "CLEAR": partial(page_reset, saved=False),
        "PRINT": page_print, "DESTFILE": page_open, "DESTCLOSE": page_close, "COPY": page_copy,
    },
)
