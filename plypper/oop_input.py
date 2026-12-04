"""The KeyInput SuperClass and the EINGABE function in OOP.LIB."""

from functools import partial

from .classy import ClassInstance
from .compiler import compile_macro
from .oop import input_bounds, paint_input
from .oop_menus import lines as message_lines, make, menu_color, put, system_color


# The GET exposes its editable buffer through a Clipper codeblock.
GET_VALUE = compile_macro("IIf(PCount() > 0, VALUE := UPDATED, VALUE)", ("VALUE", "UPDATED"))


def x2c(vm, value=None, *_):
    kind = vm.valtype(value)
    if kind == "C":
        return value
    if kind == "N":
        return vm.str(value).strip(" ")
    if kind == "D":
        return vm.dates.render(value)
    if kind == "L":
        return "T" if value else "F"
    return {"U": "NIL", "A": "[...]", "B": "{...}", "M": "(...)"}.get(kind, "")


def key_input(vm, *_):
    registry = vm.superclasses
    definition = registry.definitions.get("KEYINPUT")
    if definition is None:
        registry.begin("KEYINPUT")
        for field in ("TOP", "LEFT", "BOTTOM", "RIGHT", "HEADLINE", "MESSAGE", "VALUE", "VARTYPE",
                      "PICTURE", "ORIGINAL", "MAXWIDTH"):
            registry.add_field(field)
        registry.field_visibility("R")
        registry.add_field("OWINDOW")
        registry.add_method("NEWKEYINPUT", partial(configure, vm))
        registry.add_method("NEWKEYINPU", partial(configure, vm))
        registry.add_method("READ", partial(read, vm))
        registry.add_method("HIDE", partial(hide, vm))
        handle = registry.finish("KEYINPUT")
    else:
        handle = definition.handle
    return registry.new_object(handle)


def configure(vm, instance, *arguments):
    from .runtime import Cell

    args = [arg if isinstance(arg, Cell) else Cell(arg) for arg in arguments[:5]]
    args.extend(Cell() for _ in range(5 - len(args)))
    value, picture, width, message, title = args
    if width.value is None:
        width.value = 15
    if value.value is None:
        value.value = " " * int(width.value)
    if picture.value is None:
        picture.value = ("9" if vm.valtype(value.value) == "N" else "X") * int(width.value)
    if message.value is None:
        message.value = " "
    if title.value is None:
        title.value = " "

    fields = instance.values
    if fields["VALUE"] is None:
        fields.update(TOP=0, LEFT=0, BOTTOM=0, RIGHT=0)
        for name, argument in (("HEADLINE", title), ("MESSAGE", message), ("PICTURE", picture)):
            fields[name] = vm.invoke("X2C", [argument.value])
        # DOS calls ALLTRIM on the still-NIL instance field. A BREAK leaves
        # the fields above intact. A returning handler allows setup to continue.
        fields["ORIGINAL"] = vm.invoke("ALLTRIM", [fields["VALUE"]])
        fields.update(MAXWIDTH=width.value, VALUE=vm.invoke("X2C", [value.value]), VARTYPE=vm.valtype(value.value))
    return instance


def paint_oop_input(vm, bounds, lines, title, picture):
    top, left, bottom, right = bounds
    width = right - left - 2
    colors = menu_color(vm, "MESSAGES")
    window = make(vm, "WINDOW", "NEWWINDOW", *bounds, colors)
    vm.get_member(window, "SHOW", [])
    put(vm, top, left, vm.center(title, width + 3, " ", True), menu_color(vm, "ALERTS"))
    for offset, line in enumerate(lines, 2):
        put(vm, top + offset, left + 2, line, colors)
    edge = top + len(lines) + 3
    vm.invoke("KANTE", [edge, left + 2, bottom - 1, right - 2, colors, False, True])
    return window, edge + 1, left + (width - len(picture) + 4) // 2


def read(vm, instance):
    from .runtime import Block, Cell

    fields = instance.values
    screen = vm.terminal
    lines = message_lines(vm, fields["MESSAGE"] or "")
    title, picture = fields["HEADLINE"], fields["PICTURE"]
    title_width = vm.len(title)
    width = int(fields["MAXWIDTH"])
    bounds = input_bounds(screen, lines, title_width, width)
    fields.update(zip(("TOP", "LEFT", "BOTTOM", "RIGHT"), bounds))
    if vm.find_memvar("OSYSTEM") is None:
        return vm.signal_error("OSYSTEM", 1003, description="Variable does not exist", gencode=12)
    strict = vm.library_profile == "oop"
    if strict:
        window, row, col = paint_oop_input(vm, bounds, lines, title, picture)
        color = system_color(vm, "OCOLORS", "ENHANCED")
    else:
        window, row, col = paint_input(screen, bounds, lines, title, picture)
        color = "N/W"
    fields["OWINDOW"] = window
    cell = Cell(fields["VALUE"][:width].ljust(width))
    block = Block(["UPDATED"], GET_VALUE, {"VALUE": cell})
    definition = vm.native_classes["GET"]
    field = vm.initialize_native(ClassInstance(definition), definition,
                                 [row, col, block, cell.value, picture, ",".join([color] * 4)])
    screen.set_cursor_style(1)
    scoreboard, confirm = vm.form.scoreboard, vm.form.confirm
    vm.form.scoreboard, vm.form.confirm = False, True
    if strict:
        vm.invoke("READMODAL", [[field]])
        settings = vm.get_member(vm.memvar("OSYSTEM").value, "OSETS")
        vm.get_member(settings, "REFRESHSETS", [])
    else:
        try:
            vm.invoke("READMODAL", [[field]])
        finally:
            vm.form.scoreboard, vm.form.confirm = scoreboard, confirm
    fields["VALUE"] = cell.value.strip(" ")
    return instance


def hide(vm, instance):
    vm.get_member(instance.values["OWINDOW"], "HIDE", [])
    return instance


def oop_eingabe(vm, *args):
    obj = vm.invoke("KEYINPUT", [])
    obj = vm.get_member(obj, "NEWKEYINPUT", list(args))
    vm.get_member(obj, "READ", [])
    vm.get_member(obj, "HIDE", [])
    return vm.get_member(obj, "VALUE")
