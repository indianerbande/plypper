"""Read and update the ObjectDB user catalog for the default legacy key."""

from dataclasses import dataclass
from hmac import compare_digest
from pathlib import Path
import re

from .dbf import Table
from .locking import TableLocks
from .numeric import NUMERIC_TYPES
from .oop_system import argument
from .storage import FilePaths, data_path


USER_FIELDS = (("F1", "C", 15, 0), ("F2", "C", 10, 0), ("F3", "C", 1, 0),
               ("F4", "C", 8, 0), ("F5", "L", 1, 0))


def catalog_path(directory=None):
    return data_path(FilePaths.native(directory or "") / "SYSUSERS.DBF", "")


def encoded_field(value, width):
    plain = value.encode("cp437")[:width].ljust(width, b" ")
    # ObjectDB 1.2j uses this default transform for the fixed-width catalog fields.
    mask = b"\xed\xe9\xe3\xf2\xe1\xee"
    return bytes(byte ^ mask[index % len(mask)] for index, byte in enumerate(plain))


def read_catalog(path):
    if path.exists():
        catalog = Table.read(path)
        fields = tuple((field.name, field.kind, field.length, field.decimals) for field in catalog.fields)
        if fields != USER_FIELDS:
            raise ValueError(f"Invalid ObjectDB user catalog: {path}")
        return catalog
    return Table.create(path, USER_FIELDS)


def add_user(vm, user=None, password=None, level=None, directory=None, *_):
    user, password, level, directory = map(argument, (user, password, level, directory))
    if user is None or password is None or level is None:
        return -3
    if not isinstance(user, str) or not isinstance(password, str):
        return vm.signal_error("ODADDUSER", 3012, [user, password], subsystem="BASE")
    if type(level) not in NUMERIC_TYPES:
        return vm.signal_error(">", 1075, [level, 9])
    path = catalog_path(directory)
    lease = TableLocks(path, shared=True)
    try:
        if not lease.lock_table():
            return -2
        with lease.serialize("write"):
            catalog = read_catalog(path)
            user_field, password_field, level_field, *_ = catalog.fields
            encoded_user = encoded_field(user, user_field.length)
            if any(row[0] != ord("*") and row[user_field.span] == encoded_user for row in catalog.records):
                return -1
            row = bytearray(b" " * catalog.record_size)
            row[user_field.span] = encoded_user
            row[password_field.span] = encoded_field(password, password_field.length)
            row[level_field.span] = encoded_field(str(min(max(int(level), 0), 9)), level_field.length)
            catalog.records.append(row)
            catalog.write()
            return 0
    finally:
        lease.close()


@dataclass
class UserSession:
    path: Path
    lease: TableLocks
    record: int
    log_name: str
    was_active: bool

    def transaction_flag(self, active):
        with self.lease.serialize("write"):
            catalog = read_catalog(self.path)
            row = catalog.records[self.record - 1]
            row[catalog.fields[4].span] = b"T" if active else b"F"
            catalog.write()

    def close(self):
        self.lease.close()


def authenticate(directory, user, password):
    if not isinstance(user, str) or not isinstance(password, str):
        return None
    path = catalog_path(directory)
    if not path.is_file():
        return None
    lease = TableLocks(path, shared=True)
    accepted = False
    try:
        with lease.serialize("write"):
            catalog = read_catalog(path)
            user_field, password_field, *_ = catalog.fields
            wanted_user = encoded_field(user, user_field.length)
            supplied_password = encoded_field(password, password_field.length)
            for record, row in enumerate(catalog.records, 1):
                if row[0] != ord("*") and compare_digest(row[user_field.span], wanted_user):
                    if compare_digest(row[password_field.span], supplied_password) and lease.lock_record(record):
                        log_field, active = catalog.fields[3:]
                        log_name = log_field.decode(row[log_field.span]).rstrip().upper()
                        was_active = active.decode(row[active.span])
                        if not was_active and not re.fullmatch(r"OD[0-9]{6}", log_name):
                            log_name = f"OD{record - 1:06d}"
                            row[log_field.span] = log_field.encode(log_name)
                            catalog.write()
                        accepted = True
                        return UserSession(path, lease, record, log_name, was_active)
                    return None
    finally:
        if not accepted:
            lease.close()
    return None
