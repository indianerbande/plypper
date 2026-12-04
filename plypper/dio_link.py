"""Link the Clipper part of a locally supplied DIO4CL53 source installation."""

from collections import deque

from .compiler import LinkError, called_names, compile_module, link
from .preprocessor import STANDARD_HEADER


MODULES = ("DIORTNS", "DIOBROW", "DIOCALC", "DIOCOLOR", "DIODAT2", "DIODISP", "DIOFILE",
           "DIOHELP", "DIOMENU", "DIOMISC", "DIONETW", "DIOPICK", "DIOPRINT", "DIODIR", "DIOGETS")


def link_sources(application, builtins, directory, includes, *, debug=False):
    if not directory.is_dir():
        raise LinkError(f"DIO4CL53 source directory does not exist: {directory}")
    files = {path.name.upper(): path for path in directory.iterdir()}
    app_names = {r.name[:10]: r.name for r in application if not r.static}
    modules = {}
    owners = {}
    for module in MODULES:
        path = files.get(module + ".PRC")
        if path is None:
            raise LinkError(f"Missing {module}.PRC in {directory}")
        library = compile_module(path, includes, [], False, short_locals=True, dio_dialect=True,
                                 headers=(STANDARD_HEADER.with_name("SET.CH"),))
        modules[module] = library
        for routine in library:
            if not routine.static:
                owners[routine.name[:10]] = module

    pending = deque(application)
    routines = []
    selected = set()
    exported = dict(app_names)
    while pending:
        routine = pending.popleft()
        routines.append(routine)
        needed = set(routine.dependencies).union(called_names(routine.code))
        if {"OPENWIN", "CLOSEWIN", "SLCTWIN"}.intersection(needed):
            needed.add("WINTEXTCOLOR")
        for symbol in sorted(needed):
            key = symbol[:10]
            module = owners.get(key)
            if module is None or module in selected or key in app_names:
                continue
            selected.add(module)
            for item in modules[module]:
                if item.static or item.name[:10] not in app_names:
                    pending.append(item)
                if not item.static:
                    exported.setdefault(item.name[:10], item.name)
    # Calls and EXTERNAL declarations may use the truncated Blinker spelling.
    program = link(routines, builtins, debug=debug, link_names=exported)
    program["library_profile"] = "dio4cl53"
    return program
