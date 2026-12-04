"""Link the Clipper part of a locally supplied DIO source installation."""

from collections import deque
from dataclasses import replace

from .compiler import LinkError, called_names, compile_module, link
from .dio52 import DIO_PRG_PROFILES, DIO_PROFILES, DIO52_MENUS
from .preprocessor import STANDARD_HEADER, Preprocessor
from .syntax import Location


MODULES = ("DIORTNS", "DIOBROW", "DIOCALC", "DIOCOLOR", "DIODAT2", "DIODISP", "DIOFILE",
           "DIOHELP", "DIOMENU", "DIOMISC", "DIONETW", "DIOPICK", "DIOPRINT", "DIODIR", "DIOGETS")


def link_sources(application, builtins, directory, includes, *, profile="dio4cl53", debug=False):
    if not directory.is_dir():
        raise LinkError(f"{profile.upper()} source directory does not exist: {directory}")
    # Keep only this archive's native routines. Applications can define their own.
    builtins = builtins - (set().union(*DIO_PROFILES.values()) - DIO_PROFILES[profile].keys())
    if profile != "dio4cl52":
        builtins = builtins - {"_PLYPPER_DIO52_SCOREBOARD"}
    files = {path.name.upper(): path for path in directory.iterdir()}
    app_names = {r.name[:10]: r.name for r in application if not r.static}
    modules = {}
    owners = {}
    # WCL 3.0 has neither the directory validators nor the replacement GET system.
    # Both 5.2 archives ship DIORTNS as a C object provided by the runtime.
    extension = ".PRG" if profile in DIO_PRG_PROFILES else ".PRC"
    headers = [STANDARD_HEADER.with_name("SET.CH")]
    if profile in DIO_PRG_PROFILES:
        # The WCL 3.0 PRGs use K_* constants without including INKEY.CH.
        headers.append(Preprocessor(includes).find_include("INKEY.CH", Location(directory / "DIOCALC.PRG", 1)))
    for module in MODULES:
        if profile != "dio4cl53" and module == "DIORTNS":
            continue
        if profile in DIO_PRG_PROFILES and module in ("DIODIR", "DIOGETS"):
            continue
        filename = module + extension
        path = files.get(filename)
        if path is None:
            raise LinkError(f"Missing {filename} in {directory}")
        library = compile_module(path, includes, [], False, short_locals=True, dio_dialect=True,
                                 headers=headers)
        # Use the measured menu returns and the WCL 3.1 object's insert indicator.
        if profile != "dio4cl53" and module == "DIOMENU":
            if not DIO52_MENUS.keys() <= {r.name for r in library if not r.static}:
                raise LinkError(f"{path} lacks the menu entry points required by {profile.upper()}")
            library = [r for r in library if r.static or r.name not in DIO52_MENUS]
        elif profile == "dio4cl52" and module == "DIOGETS":
            library = [replace(r, code=[["CALL", "_PLYPPER_DIO52_SCOREBOARD", 0], ["RETURN"]], locations={})
                       if r.static and r.name == "SHOWSCOREBOARD" else r for r in library]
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
    program["library_profile"] = profile
    return program
