"""Timer and mouse-region state for the Flipper event queue."""

from dataclasses import dataclass
from datetime import datetime
from time import monotonic

BIOS_TICK_RATE = 18.2065


@dataclass(frozen=True)
class Region:
    bounds: tuple[int, int, int, int]
    scan: int
    cursor: int

    def contains(self, point):
        x1, y1, x2, y2 = self.bounds
        return x1 <= point.x <= x2 and y1 <= point.y <= y2


def bios_time():
    now = datetime.now()
    seconds = (now.hour * 60 + now.minute) * 60 + now.second + now.microsecond / 1_000_000
    return int(seconds * BIOS_TICK_RATE) & 0xFFFF


class InputState:
    def __init__(self):
        self.region_count = 0
        self.regions = {}
        self.regions_on = True
        self.region = 0
        self.mask = 0x7F
        self.movement = False
        self.mouse_flags = 0
        self.tick = 0
        self.key_flags = 0
        self.timer_deadline = None
        self.timer_remaining = None
        self.timer_interval = 0
        self.mouse_deadline = None
        self.mouse_delay = 0
        self.mouse_interval = 0

    def region_init(self, count):
        self.region_count = max(0, int(count))
        self.regions.clear()
        self.regions_on = True
        self.region = 0

    def region_set(self, region, *values):
        region = int(region)
        if region == 0 or not 1 <= region <= self.region_count:
            return
        if len(values) == 1 and region in self.regions:
            previous = self.regions[region]
            self.regions[region] = Region(previous.bounds, previous.scan, int(values[0]))
        elif len(values) == 6:
            x1, y1, x2, y2, scan, cursor = map(int, values)
            self.regions[region] = Region((min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)), scan, cursor)

    def toggle_regions(self, enabled):
        self.regions_on = enabled
        if not enabled:
            self.region = 0

    def region_at(self, pointer):
        if self.regions_on:
            return next((i for i in sorted(self.regions) if self.regions[i].contains(pointer)), 0)
        return 0

    def region_key(self, scan):
        if self.regions_on and scan:
            return next((i for i in sorted(self.regions) if self.regions[i].scan == scan), 0)
        return 0

    def pointer(self, before, after):
        moved = (before.x, before.y) != (after.x, after.y)
        self.movement |= moved
        flags = int(moved)
        for i in range(3):
            mask = 1 << i
            if (before.buttons ^ after.buttons) & mask:
                flags |= 1 << (2 * i + (1 if after.buttons & mask else 2))
        if before.buttons != after.buttons:
            self.mouse_deadline = monotonic() + self.mouse_delay if after.buttons and self.mouse_delay else None
        self.mouse_flags = flags

    def mickey(self):
        moved = self.movement
        self.movement = False
        return int(moved)

    def flag(self, flags, number):
        number = int(number)
        return int(1 <= number <= 8 and bool(flags & (1 << (number - 1))))

    def time_set(self, wait, repeat):
        self.timer_deadline = monotonic() + max(0, float(wait)) / BIOS_TICK_RATE
        self.timer_interval = max(0, float(repeat)) / BIOS_TICK_RATE
        self.timer_remaining = None

    def time_stop(self):
        if self.timer_deadline is not None:
            self.timer_remaining = max(0, self.timer_deadline - monotonic())
            self.timer_deadline = None

    def time_start(self):
        if self.timer_remaining is not None:
            self.timer_deadline = monotonic() + self.timer_remaining
            self.timer_remaining = None

    def repeat(self, delay, frequency):
        self.mouse_delay = max(0, float(delay)) / BIOS_TICK_RATE
        self.mouse_interval = max(0, float(frequency)) / BIOS_TICK_RATE
        self.mouse_deadline = None

    def pending(self):
        return self.timer_deadline is not None or self.mouse_deadline is not None

    def scheduled(self):
        now = monotonic()
        if self.timer_deadline is not None and now >= self.timer_deadline:
            self.timer_deadline = now + self.timer_interval if self.timer_interval else None
            return 16
        if self.mouse_deadline is not None and now >= self.mouse_deadline:
            self.mouse_deadline = now + self.mouse_interval if self.mouse_interval else None
            return 4
        return 0


def cursor_patterns():
    """Build the standard cursor shapes as host-side XOR masks."""
    shapes = (
        {(x, y) for y in range(12) for x in range(y // 2 + 1)},
        {(x, y) for y in range(12) for x in (0, y // 2)},
        {(x, y) for y in range(16) for x in range(16) if x in (0, 15) or y in (0, 15)},
        {(x, y) for y in range(16) for x in range(16) if (x == 7 or y == 7) and (x, y) != (7, 7)},
        {(x, y) for y in range(16) for x in (y, 15 - y)},
        {(x, y) for y in range(16) for x in range(16) if y in (0, 15) or x in (y // 2, 15 - y // 2)},
        {(x, y) for y in range(16) for x in range(16)
         if (x in (5, 6) and 0 <= y <= 9) or (4 <= x <= 10 and 8 <= y <= 15)},
        {(x, y) for y in range(16) for x in range(16) if x == 7 or y == 7},
        {(x, y) for y in range(16) for x in range(16) if x == 0 or y == 0},
    )
    return {i: (7 if i in (4, 5, 8) else 0, 7 if i in (4, 5, 8) else 0, (0xFFFF,) * 16,
                tuple(sum(0x8000 >> x for x in range(16) if (x, y) in shape) for y in range(16)))
            for i, shape in enumerate(shapes, 1)}


CURSOR_PATTERNS = cursor_patterns()
