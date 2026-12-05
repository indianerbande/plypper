"""Per-program registry for the RDDs supplied by the Plypper runtime."""

from .numeric import NUMERIC_TYPES


RDT_FULL = 1
RDT_TRANSFER = 2
RDT_HIDDEN = 255

# Registration order observed with the linked CA-Clipper drivers.
STARTUP_DRIVERS = (
    "DBF", "DBFBLOB", "DBFMEMO", "DBFIV", "DBFMDX", "DBFNDX", "DBFNTX",
    "_DBFCDX", "DBFCDX", "DELIM", "SDF",
)
TRANSFER_DRIVERS = {"DELIM", "SDF"}
DRIVER_DEPENDENCIES = {
    "DBFMDX": ("DBFIV",),
    "DBFCDX": ("_DBFCDX",),
}


def driver_type(value, default):
    return int(value) & 0xFFFF if type(value) in NUMERIC_TYPES else default


class RddRegistry:
    def __init__(self, linked_drivers=(), *, has_default=True):
        self.drivers = {}
        requested = set(linked_drivers)
        if has_default:
            requested.add("DBFNTX")
        for name in STARTUP_DRIVERS:
            if name in requested:
                self.activate(name)

    def activate(self, name):
        """Make a linked provider or a driver selected through a data operation visible."""
        name = name.upper()
        if name not in STARTUP_DRIVERS:
            return
        if name not in TRANSFER_DRIVERS:
            self.drivers.setdefault("DBF", RDT_FULL)
        for dependency in DRIVER_DEPENDENCIES.get(name, ()):
            self.drivers.setdefault(dependency, RDT_FULL)
        self.drivers.setdefault(name, RDT_TRANSFER if name in TRANSFER_DRIVERS else RDT_FULL)

    def listing(self, kind=None):
        kind = driver_type(kind, 0)
        return [name for name, registered_type in self.drivers.items()
                if registered_type != RDT_HIDDEN and (kind == 0 or registered_type == kind)]

    def register(self, name=None, kind=None):
        original = name if isinstance(name, str) else ""
        if len(original) > 8:
            raise ValueError(f"Internal RDD error 9003: driver name exceeds eight characters ({original!r})")
        name = original.rstrip(" ").upper()
        if original and name not in STARTUP_DRIVERS:
            raise ValueError(f"Internal RDD error 9002: driver is unavailable ({original!r})")
        if name in self.drivers:
            raise ValueError(f"Internal RDD error 9001: driver is already registered ({name!r})")
        self.drivers[name] = driver_type(kind, RDT_FULL)
