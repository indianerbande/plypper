"""Runtime switches and device queries for the Clipper Tools text-mode profile."""

import os
import re

from .numeric import NUMERIC_TYPES
from .tool_sound import sound


class ToolsSettings:
    def __init__(self):
        self.function_keys = {}
        self.read_only = False
        self.carry = False
        self.dos_error = 0
        self.last_error = 0
        self.last_tools_error = 0
        self.clipper_options = {}
        for key, number in re.findall(r"([a-z]+)[:=]?([0-9]+)", os.environ.get("CLIPPER", ""), re.I):
            self.clipper_options[key.upper()] = int(number)

    def clipper_option(self, key=None):
        return self.clipper_options.get(key.upper(), -1) if isinstance(key, str) else -1

    def function_key(self, number=None, text=None):
        if type(number) not in NUMERIC_TYPES or not 1 <= int(number) <= 48:
            return ""
        number = int(number)
        if text is None:
            return self.function_keys.get(number, "")
        self.function_keys[number] = text
        return ""

    def switch(self, name, value=None):
        previous = getattr(self, name)
        if type(value) is bool:
            setattr(self, name, value)
        return previous

    def set_dos_error(self, value=None):
        previous = self.dos_error
        if type(value) in NUMERIC_TYPES:
            self.dos_error = int(value) & 65535
        return previous

    def record_error(self, code, *, tools=True):
        if tools:
            self.last_tools_error = code
        if code:
            self.last_error = code

    def extended_error(self, field, tools=False):
        if field == "code" and tools is True:
            return self.last_tools_error
        self.last_tools_error = 0
        if field == "code":
            return self.last_error
        if field == "action":
            return int(bool(self.last_error))
        if field == "class" and self.last_error in (2, 3):
            return 8
        return 0

    def dos_result(self, result):
        self.record_error(max(0, -result))
        return result


def device_switch(vm, value=None):
    previous = vm.printer.device == "PRINTER"
    if type(value) is bool:
        vm.printer.select("PRINTER" if value else "SCREEN")
    return previous


def has_memo(vm):
    table = vm.work_areas.current.table
    return table is not None and table.memo is not None


def video_compatibility(vm, installed=False):
    return installed is not True


# The reference text adapter is VGA. The Tools queries distinguish an
# installed card from compatibility with its text modes.
TOOLS_SETTINGS = {
    **{name: video_compatibility for name in ("ISCGA", "ISEGA", "ISHERCULES", "ISMCGA", "ISMONO", "ISPGA")},
    "ISVGA": lambda vm, *args: True,
    "CPUTYPE": lambda vm: 8,
    "PCTYPE": lambda vm: 252,
    "ISAT": lambda vm: True,
    "NUMBUFFERS": lambda vm: 50,
    "ISMATH": lambda vm: True,
    "ISANSI": lambda vm: vm.terminal.probe_ansi(),
    "ISIPX": lambda vm: False,
    "ISSPX": lambda vm: False,
    **dict.fromkeys(("PPCRECFREE", "PPCSNDFREE", "PPCRECDISC", "PPCRECFAIL", "PPCRECTOT",
                     "PPCSNDFAIL", "PPCSNDTOT", "PPCRECCNT", "PPCSNDCNT"), lambda vm, *args: -1),
    "ISDEBUG": lambda vm: vm.debugger is not None,
    "ISDBT": has_memo,
    "CSETCLIP": lambda vm, *args: vm.tools_settings.clipper_option(*args),
    "CSETFUNC": lambda vm, *args: vm.tools_settings.function_key(*args),
    "CSETCARR": lambda vm, *args: vm.tools_settings.switch("carry", *args),
    "CSETDEVI": device_switch,
    "CSETRDONLY": lambda vm, *args: vm.tools_settings.switch("read_only", *args),
    "CSETLDEL": lambda vm, *args: vm.form.delimiter_chars[:1],
    "CSETRDEL": lambda vm, *args: vm.form.delimiter_chars[1:2],
    "CSETMARG": lambda vm, *args: vm.printer.margin,
    "CSETSNOW": lambda vm, *args: False,
    "DOSERROR": lambda vm, *args: vm.tools_settings.set_dos_error(*args),
    "ERRORCODE": lambda vm, tools=False: vm.tools_settings.extended_error("code", tools),
    "ERRORACT": lambda vm: vm.tools_settings.extended_error("action"),
    "ERRORBASE": lambda vm: vm.tools_settings.extended_error("class"),
    "ERRORORG": lambda vm: vm.tools_settings.extended_error("origin"),
    "SOUND": lambda vm, *args: sound(vm.terminal.display, *args),
}
