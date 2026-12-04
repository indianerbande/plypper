"""Undo a Plypper ObjectDB commit interrupted between table writes."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from uuid import uuid4
from zipfile import BadZipFile, ZipFile

from .locking import TableLocks, acquire
from .objectdb import get, table_file
from . import storage
from .storage import FilePaths, read_numbered_members, restore_files, write_journal


RECOVERY_SUFFIXES = {".DBT", ".FPT", *(f".K{number:02}" for number in range(1, 100))}


def recovery_path(database):
    data = FilePaths.native(get(database, "DBPATH") or "").resolve()
    logs = get(database, "LOGPATH")
    directory = FilePaths.native(logs).resolve() if logs else data
    identity = sha256(f"{data}\0{get(database, 'NAME')}".encode("utf-8")).hexdigest()[:20]
    return directory / f".plypper-objectdb-{identity}.journal"


def native_receipt_path(database):
    return recovery_path(database).with_suffix(".dos-logs")


def transaction_tables(database, paths):
    declared = {table_file(table).resolve() for table in (get(database, "ATABLES") or ())}
    tables = set(paths) & declared
    receipt = native_receipt_path(database)
    minimum_tables = 1 if receipt in paths else 2
    if len(tables) < minimum_tables or len(set(paths)) != len(paths):
        raise ValueError("Invalid ObjectDB recovery group")
    for path in paths:
        if path != path.resolve() or ":" in path.name or (
            path not in tables and path != receipt
            and not any(path.parent == table.parent and path.stem.casefold() == table.stem.casefold()
                        and path.suffix.upper() in RECOVERY_SUFFIXES for table in tables)
        ):
            raise ValueError("Invalid ObjectDB recovery member")
    return tables


def objectdb_recover(database):
    journal = recovery_path(database)
    if not journal.is_file():
        return
    with acquire(journal.with_suffix(".lock"), wait=True):
        if not journal.is_file():
            return
        try:
            with ZipFile(journal) as archive:
                manifest = json.loads(archive.read("paths.json"))
                paths = manifest.get("paths") if isinstance(manifest, dict) else None
                if not isinstance(paths, list) or not all(isinstance(name, str) for name in paths):
                    raise ValueError("Invalid ObjectDB recovery paths")
                paths = [Path(name) for name in paths]
                tables = transaction_tables(database, paths)
                originals = read_numbered_members(archive, paths)
        except (BadZipFile, KeyError, ValueError) as error:
            raise ValueError(f"Invalid ObjectDB recovery journal: {journal}") from error
        with ExitStack() as locks:
            for table in sorted(tables):
                lease = TableLocks(table, shared=True)
                locks.callback(lease.close)
                if not lease.lock_table():
                    raise ValueError(f"ObjectDB recovery table is locked: {table}")
                locks.enter_context(lease.serialize("write"))
            restore_files(originals)
            journal.unlink()


def write_objectdb_group(database, files):
    journal = recovery_path(database)
    paths = [path.resolve() for path, _ in files]
    transaction_tables(database, paths)
    with acquire(journal.with_suffix(".lock"), wait=True):
        if journal.exists():
            raise ValueError("An interrupted ObjectDB commit must be recovered before writing")
        originals = [(path, path.read_bytes() if path.exists() else None) for path in paths]
        write_journal(journal, originals, transaction=uuid4().hex)
        try:
            for path, contents in files:
                storage.atomic_write(path, contents)
        except OSError:
            restore_files(originals)
            journal.unlink()
            raise
        journal.unlink()
