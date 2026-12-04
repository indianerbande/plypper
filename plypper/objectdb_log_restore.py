"""Explicitly undo complete update chains from a native ObjectDB log."""

from collections import defaultdict
from dataclasses import replace
import re

from .objectdb import db_begin, db_commit, db_error, db_rollback, get, table_area, table_file, table_open, table_primary, table_snapshot, table_structure
from .objectdb_index import build_key
from .objectdb_log_check import log_basename, physical_state, record_images
from .objectdb_native_log import read_native_log
from .objectdb_rules import check_references
from .storage import FilePaths


def declared_table(database, name):
    key = log_basename(name).upper()
    matches = [table for table in get(database, "ATABLES")
               if key in (get(table, "ALIAS"), get(table, "FILENAME"))]
    if len(matches) != 1:
        raise ValueError(f"Log table {name} has no unambiguous ObjectDB declaration")
    return matches[0]


def check_indexes(area):
    dbf = area.area().path
    tracked = {index.path.resolve() for index in area.indexes if index.persistent}
    for path in dbf.parent.iterdir():
        if path.stem.casefold() == dbf.stem.casefold():
            suffix = path.suffix.upper()
            if (re.fullmatch(r"\.K[0-9]{2}", suffix) or suffix in (".NTX", ".CDX")) and path.resolve() not in tracked:
                raise ValueError(f"Undeclared or unsupported index for {dbf.name}: {path.name}")


def lock_tables(vm, database, tables):
    areas = {}
    paths = set()
    for table in sorted(tables, key=table_file):
        path = table_file(table).resolve()
        alias = get(table, "ALIAS")
        stat = path.stat()
        identity = stat.st_dev, stat.st_ino
        if identity in paths:
            raise ValueError(f"Duplicate table file declared for {alias}")
        paths.add(identity)
        if not table_open(vm, table, create=False, repair_indexes=False):
            raise ValueError(f"Cannot open existing DBF for {alias}")
        area = table_area(vm, table)
        if not area.lock_table():
            raise ValueError(f"Table is locked: {alias}")
        database.transaction_areas.add(area)
        area.defer_flush = True
        areas[table] = area
    return areas


def undo_plan(area, recno, entries):
    table = area.area()
    label = f"{area.alias} record {recno}"
    if recno > len(table.records):
        raise ValueError(f"Log record number is outside its DBF: {label}")
    chain = []
    for entry in entries:
        try:
            before, after = record_images(table.fields, entry)
        except ValueError as error:
            raise ValueError(f"{label}: {error}") from error
        if chain and chain[-1] != before:
            raise ValueError(f"Log contains a discontinuous update chain: {label}")
        if not chain:
            chain.append(before)
        chain.append(after)
    current = physical_state(table, table.records[recno - 1])
    if current not in chain:
        raise ValueError(f"DBF record differs from its log images: {label}")
    return chain[0] if current != chain[0] else None


def restore_record(area, recno, state):
    active, image = state
    physical = area.writable_table()
    before = physical.records[recno - 1]
    row = before.copy()
    row[0] = ord(" ") if active else ord("*")
    working = physical
    if physical.memo is not None:
        working = replace(physical, memo=replace(physical.memo, data=physical.memo.data.copy()))
    for field, value in zip(physical.fields, image):
        if field.kind == "M":
            value = working.field_bytes(field, value, before[field.span])
        row[field.span] = value
    area.require_record_lock(recno)
    area.replace_record(physical, working, before, row, recno, area.indexes)


def verify_unique_keys(table, area):
    physical = area.area()
    primary = table_primary(None, table)
    primary_fields = [physical.field(position) for position in get(primary, "ACOLPOS")] if primary is not None else []
    for declaration in get(table, "AINDICES"):
        if not get(declaration, "LUNIQUE"):
            continue
        key = build_key(area, declaration)
        seen = set()
        for recno, row in enumerate(physical.records, 1):
            if row[0] == ord("*"):
                continue
            if declaration is primary and any(not row[field.span].strip(b" ") for field in primary_fields):
                raise ValueError(f"Recovery would leave an empty primary key: {area.alias}, record {recno}")
            value = key.for_record(physical, row, recno)
            if value is not None:
                if value in seen:
                    raise ValueError(f"Recovery would duplicate a unique key: {area.alias}, record {recno}")
                seen.add(value)


def recover_log(vm, database, path, *, records=None, receipt=None):
    if not get(database, "CONNECTED"):
        db_error(vm, 958, "The database is not connected")
        return False
    if get(database, "INPROCESS"):
        db_error(vm, 912, "Cannot recover a log during a transaction")
        return False
    started, committed = False, False
    try:
        if not isinstance(path, str) or not path:
            raise ValueError("A native ObjectDB .LOG file is required")
        if records is None:
            records = read_native_log(FilePaths.native(path))
        changed = defaultdict(list)
        for entry in records:
            table = declared_table(database, entry.table)
            if get(table, "READONLY") or not get(table, "TRANSACT"):
                raise ValueError(f"Recovery requires a writable transactional table: {entry.table}")
            changed[table, entry.record].append(entry)
        tables = {table for table, _ in changed}
        if not tables and receipt is None:
            return 0
        children = {table for table in tables if table.foreign_keys}
        children.update(rule.child for table in tables for rule in table.references)
        related = {rule.parent for table in children for rule in table.foreign_keys}
        started = bool(db_begin(vm, database))
        if not started:
            return False
        areas = lock_tables(vm, database, tables | children | related)
        for table in tables:
            area = areas[table]
            if area.structure() != table_structure(table):
                raise ValueError(f"DBF structure differs from its ObjectDB declaration: {area.alias}")
            check_indexes(area)
        plan = []
        for (table, recno), entries in changed.items():
            area = areas[table]
            image = undo_plan(area, recno, entries)
            if image is not None:
                if image[0]:
                    for column, value in zip(get(table, "ACOLUMNS"), entries[0].before):
                        if value is None and get(column, "NOTNULL"):
                            raise ValueError(f"Recovery would leave a null required field: {area.alias}, record {recno}")
                plan.append((area, recno, image))
        saved = get(database, "TXCHANGES")
        cursors = {}
        for area, recno, image in plan:
            if area not in saved:
                saved[area] = table_snapshot(area)
                cursors[area] = area.recno()
            restore_record(area, recno, image)
        for area, recno in cursors.items():
            area.go_to(recno)
        for table in tables:
            verify_unique_keys(table, areas[table])
        for child in children:
            area = areas[child]
            for row in area.area().records:
                if row[0] != ord("*") and not check_references(vm, child, area, row):
                    return False
        committed = db_commit(vm, database, receipt=receipt)
        return len(plan) if committed else False
    except (OSError, ValueError) as error:
        db_error(vm, 913, f"Error on rollback ({error})", "RECOVERLOG")
        return False
    finally:
        if started and not committed:
            db_rollback(vm, database, keep_active=receipt is not None)
