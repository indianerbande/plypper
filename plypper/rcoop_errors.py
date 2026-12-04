"""EventError objects and the RCOOP application error block."""

from .oop_classes import new_instance
from .oop_menus import arguments


def create_event(vm, obj, *args):
    operation, description, severity = arguments(args, ["?", "?", 0], write_back=True)
    obj.values.update(FUNCTIONNAME=vm.current_routine.split(":")[-1][:10], FUNCTIONLINE=vm.input_site[1],
                      OPERATION=operation, DESCRIPTION=description, SEVERITY=severity, RECOVERED=False)
    return obj


def show_event(vm, obj, *args):
    message, header, what, during, module, levels = arguments(
        args, ["", "", "Vorgang   ", "während   ", "in Modul  ", ["Info", "Warnung", "Fehler", "Systemhalt"]],
        write_back=True)
    fields = obj.values
    severity = fields["SEVERITY"]
    title = header + " " + vm.array_get(levels, severity + 1)
    colors = {1: "N/BG,BG+/N", 2: "W+/GR,GR+/N", 3: "W+/R,R/W"}
    body = (message + " | |" if message else "") + " |".join((
        what + fields["DESCRIPTION"], during + fields["OPERATION"],
        module + fields["FUNCTIONNAME"] + "(" + str(fields["FUNCTIONLINE"]) + ")"))
    vm.invoke("NACHFRAGE", [title, body, [" OK "], None, colors.get(severity, "W+/B,B/W")])
    return obj


def event_error(vm, *_):
    return new_instance(vm, "EVENTERROR", "FUNCTIONNAME FUNCTIONLINE OPERATION DESCRIPTION SEVERITY RECOVERED",
                        {"CREATE": create_event, "INFO": show_event})


def install(vm, *_):
    from .runtime import Block
    vm.error_block(Block(["E"], [["GET_LOCAL", "E"], ["CALL", "_PLYPPER_RCOOP_ERROR", 1], ["RETURN"]], {}))


def log_error(vm, error, reason):
    enabled = vm.find_memvar("LERRORFILE")
    if enabled is None or not enabled.value:
        return
    filename = vm.find_memvar("FILEERRORS")
    if filename is None:
        vm.signal_error("FILEERRORS", 1003, description="Variable does not exist", gencode=12)
        return
    vm.console_output = False
    try:
        vm.set_output_file(19, filename.value, True)
        vm.alternate_output = True
        vm.qqout("─" * 79)
        vm.qout("Error: ")
        vm.qqout(vm.invoke("DATE", []))
        vm.qqout(" " + vm.invoke("TIME", []))
        vm.qout("─" * 79)
        vm.qout()
        vm.qout(reason)
        vm.qout()
        vm.qout("Error ..." if error.get("SEVERITY") > 1 else "Warning ...")
        vm.qout()
        vm.qout("ErrorObject:<Instance> contains:")
        for field in ("OsCode", "SubCode", "SubSystem", "GenCode", "Description", "Filename", "Operation"):
            vm.qout("            " + field.ljust(13) + "=  ")
            vm.qqout(error.get(field.upper()))
        vm.qout()
        args = error.get("ARGS")
        if isinstance(args, list):
            for i, arg in enumerate(args, 1):
                vm.qout(f"            Args[{i:4}] -> ")
                vm.qqout("ValType: " + vm.valtype(arg) + "  =  ")
                vm.qqout(arg)
        else:
            vm.qout("            Args         =  (none)")
        vm.qout()
        vm.qout("Procedure/Function Depth:")
        vm.qout()
        for name, line in reversed(vm.error_frames):
            vm.qout("Called by ", f"{name}({line})  ")
        vm.qout()
        vm.qout()
    finally:
        vm.set_output_file(19, "")
        vm.alternate_output, vm.console_output = False, True


def handle_error(vm, error):
    from .runtime import ProgramQuit
    code = error.get("GENCODE")
    if code == 5:
        log_error(vm, error, "Division by Zero!")
        return 0
    if error.get("CANDEFAULT") and (code == 40 or (code == 21 and error.get("OSCODE") == 32)):
        vm.net_error(True)
        return False

    title = "Fehler !| " if error.get("SEVERITY") > 1 else "Warnung !| "
    text = title + "|Subsystem:   " + str(error.get("SUBSYSTEM")) + "/" + str(error.get("SUBCODE")) + "|"
    if isinstance(error.get("DESCRIPTION"), str):
        text += "Description: " + error.get("DESCRIPTION") + "|"
    if error.get("FILENAME"):
        text += "File:        " + error.get("FILENAME") + "|"
    elif error.get("OPERATION"):
        text += "Operation:   " + error.get("OPERATION") + "|"
    if error.get("OSCODE"):
        text += "|DOS Error:  (" + str(error.get("OSCODE")) + ")"
    options = [" Break ", " Quit "]
    if error.get("CANRETRY"):
        options.append(" Retry ")
    if error.get("CANDEFAULT"):
        options.append(" Ignore ")
    choice = vm.invoke("NACHFRAGE", ["Systeminfo", text, options])
    if choice in ("Retry", "Ignore"):
        log_error(vm, error, "After Error: Retry")
        return choice == "Retry"
    if choice == "Break":
        log_error(vm, error, "After Error: Break")
    vm.terminal.set_color("W/N")
    vm.terminal.clear()
    if choice == "Break":
        vm.break_sequence(error)
    log_error(vm, error, "After Error: Quit")
    vm.errorlevel = 1
    vm.qout("Please restart to finish error handling ...")
    vm.qout()
    raise ProgramQuit()


ERROR_FUNCTIONS = {"EVENTERROR": event_error, "ERRORSYS": install}
