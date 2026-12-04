"""CA-Clipper Tools keyboard state for the DOS text terminal."""

from collections import deque
from contextlib import contextmanager
from datetime import datetime, timedelta
from time import monotonic

from .numeric import NUMERIC_TYPES


def word(value):
    if isinstance(value, str):
        return int.from_bytes(value.encode("cp437")[:2], "little")
    return int(value) & 65535 if type(value) in NUMERIC_TYPES else 0


def bios_word(value):
    """Accept the Summer '87 extended-key encoding used by CT injection calls."""
    return (value & 255) << 8 if value >> 8 == 1 else value


def packed(value):
    return int(value & 65535).to_bytes(2, "little")


class ToolsKeyboard:
    def __init__(self):
        self.bios = deque()
        self.history = deque()
        self.table = []
        self.extended = True
        self.no_line = False
        self.quit_file = False
        self.quit_name = ""
        self.status = 0
        self.disabled = False
        self.indicators = {}
        self.traps = {}
        self.call_trap = None
        self.trapping = False
        self.shift_mask = self.shift_change = 0
        self.input_args = False
        self.mode = 0
        self.interval = self.alarm = None
        self.source = self.procedure = ""
        self.line = 0
        self.legacy = False

    def toggle(self, field, value=None):
        previous = getattr(self, field)
        if type(value) is bool:
            setattr(self, field, value)
        return previous

    def lock(self, mask, value=None):
        previous = bool(self.status & mask)
        if type(value) is bool and value != previous:
            self.status ^= mask
            self.shift_change |= mask
        return previous

    def emulate(self, keys=None):
        data = keys.encode("cp437") if isinstance(keys, str) else b""
        count = (len(data) + 1) // 2
        accepted = min(count, 15 - len(self.bios))
        for pos in range(0, accepted * 2, 2):
            self.bios.append(int.from_bytes(data[pos:pos + 2], "little"))
        return count - accepted

    def translation(self, key=None):
        key = word(key)
        for original, new in self.table:
            if key == original:
                return new if new < 32768 else new - 65536
        return 0

    def set_translation(self, key=None, new=None):
        if key is None:
            self.table.clear()
            return True
        key, new = word(key), bios_word(word(new))
        for index, (original, _) in enumerate(self.table):
            if key == original:
                if new in (0, key):
                    old_size = len(self.table)
                    self.table = [entry for entry in self.table if entry[0] != key]
                    self.table.extend([(0, 0)] * (old_size - 1 - len(self.table)))
                else:
                    self.table[index] = (key, new)
                break
        else:
            if new not in (0, key):
                self.table.append((key, new))
        return True

    def translations(self):
        return b"".join(packed(key) + packed(new) for key, new in self.table).decode("cp437")

    def set_table(self, table=None):
        data = table.encode("cp437") if isinstance(table, str) else b""
        self.table = [(int.from_bytes(data[i:i + 2], "little"), int.from_bytes(data[i + 2:i + 4], "little"))
                      for i in range(0, len(data) - 3, 4)]
        return True

    def record(self, code, size):
        self.history.append(code)
        while len(self.history) > size:
            self.history.popleft()

    def history_bytes(self):
        if self.legacy:
            return b"".join(packed(code & 255 if code & 255 else (code >> 8) | 256) for code in self.history)
        return b"".join(packed(code) for code in self.history)

    def set_name(self, name=None):
        self.quit_name = name if isinstance(name, str) else ""
        return bool(self.quit_name)

    def trap(self, kind, routines, name=None, option=None):
        previous = self.traps.pop(kind, "")
        if isinstance(name, str) and name.upper() in routines:
            self.traps[kind] = name.upper()
        if kind == "shift":
            self.shift_mask, self.shift_change = word(option), 0
        if kind == "input":
            self.input_args = option is True
        return previous

    def dispatch(self, kind, args):
        name = self.traps.get(kind)
        if self.trapping or not name or self.call_trap is None:
            return False
        self.trapping = True
        try:
            self.call_trap(name, args)
        finally:
            self.trapping = False
        return True

    @contextmanager
    def input_mode(self, mode):
        previous, self.mode = self.mode, mode
        try:
            yield
        finally:
            self.mode = previous

    def before_input(self, caller="", previous_line=0):
        self.dispatch("input", [caller, previous_line, "READVAR"] if self.input_args else [])
        if self.shift_change:
            changed, self.shift_change = self.shift_change, 0
            if changed & self.shift_mask:
                self.dispatch("shift", [self.status])

    def schedule_interval(self, key=None, delay=None, count=1, restart=False):
        self.interval = None
        if type(delay) not in NUMERIC_TYPES or not delay:
            return False
        seconds = float(delay) if delay > 0 else -float(delay) / 18.2
        repeats = int(count) if type(count) in NUMERIC_TYPES else 1
        self.interval = (monotonic() + seconds, bios_word(word(key)), seconds, repeats, restart is True)
        return True

    def schedule_alarm(self, key=None, clock=None):
        self.alarm = None
        if not isinstance(clock, str):
            return False
        parts = clock.split(":")
        if len(parts) > 3 or not all(len(part) == 2 and part.isascii() and part.isdigit() for part in parts):
            return False
        parts = tuple([int(p) for p in parts] + [0] * (3 - len(parts)))
        if any(value != 99 and value > upper for value, upper in zip(parts, (23, 59, 59))):
            return False
        self.alarm = (self.next_alarm(datetime.now(), parts), bios_word(word(key)), parts)
        return True

    @staticmethod
    def next_alarm(now, parts):
        candidate = now.replace(microsecond=0) + timedelta(seconds=1)
        hour, minute, second = parts
        while True:
            if hour != 99 and candidate.hour != hour:
                day = candidate + timedelta(days=int(candidate.hour > hour))
                candidate = day.replace(hour=hour, minute=0, second=0)
            elif minute != 99 and candidate.minute != minute:
                tick = candidate + timedelta(hours=int(candidate.minute > minute))
                candidate = tick.replace(minute=minute, second=0)
            elif second != 99 and candidate.second != second:
                tick = candidate + timedelta(minutes=int(candidate.second > second))
                candidate = tick.replace(second=second)
            else:
                return candidate

    def timers(self, caller="", line=0):
        now = monotonic()
        if self.interval is not None:
            due, code, delay, count, restart = self.interval
            if now >= due:
                elapsed = 1 + int((now - due) / delay)
                deliveries = min(count, elapsed) if count > 0 else elapsed
                self.bios.extend([code] * min(deliveries, max(0, 15 - len(self.bios))))
                self.interval = None if count == deliveries else (
                    due + deliveries * delay, code, delay, count - deliveries if count > 0 else count, restart,
                )
                self.source, self.procedure, self.line = "KEYSEC", caller, line
        if self.alarm is not None and datetime.now() >= self.alarm[0]:
            _, code, parts = self.alarm
            self.bios.append(code)
            self.alarm = (self.next_alarm(datetime.now(), parts), code, parts)
            self.source, self.procedure, self.line = "KEYTIME", caller, line

    def keystroke(self):
        if self.interval and self.interval[-1]:
            _, code, delay, count, restart = self.interval
            self.interval = (monotonic() + delay, code, delay, count, restart)
