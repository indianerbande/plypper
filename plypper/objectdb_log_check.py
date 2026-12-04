"""Compare complete native ObjectDB log images with DBF records."""

from pathlib import PureWindowsPath

from .dbf import Table
from .storage import data_path


def log_basename(name):
    dos = PureWindowsPath(name)
    if not name or dos.name != name or name in (".", "..") or "/" in name or "\\" in name or ":" in name:
        raise ValueError(f"ObjectDB table is not a DBF basename: {name!r}")
    return name


def normalize_image(fields, image):
    values = []
    for field, value in zip(fields, image):
        if field.kind == "M":
            if value is not None and not isinstance(value, str):
                raise ValueError(f"Invalid memo value for {field.name}")
            encoded = value or ""
        elif value is None:
            encoded = b" " * field.length
        else:
            if field.kind == "C" and isinstance(value, str) and len(value.encode("cp437")) > field.length:
                raise ValueError(f"Image exceeds the width of {field.name}")
            encoded = field.encode(value)
            if field.kind == "N" and field.decode(encoded) != value:
                raise ValueError(f"Image exceeds the precision of {field.name}")
        values.append(encoded)
    return tuple(values)


def physical_image(table, row):
    return tuple(table.field_value(field, row[field.span]) if field.kind == "M" else bytes(row[field.span])
                 for field in table.fields)


class IncompleteImage(ValueError):
    pass


def record_images(fields, entry):
    present = [image for image in (entry.before, entry.after) if image is not None]
    if not present:
        raise IncompleteImage("Log record contains neither a before nor an after image")
    if any(len(image) != len(fields) for image in present):
        raise IncompleteImage("Log record does not contain a complete DBF image")
    before = normalize_image(fields, entry.before) if entry.before is not None else None
    after = normalize_image(fields, entry.after) if entry.after is not None else None
    # A DBF retains its field bytes when a record is marked deleted.
    return (before is not None, before if before is not None else after), (
        after is not None, after if after is not None else before
    )


def physical_state(table, row):
    return row[0] != ord("*"), physical_image(table, row)


def check_images(log, directory, aliases):
    results = [None] * len(log)
    tables, observed = {}, {}
    blocked = set()
    for position in range(len(log) - 1, -1, -1):
        entry = log[position]
        name = log_basename(entry.table)
        path = aliases.get(name.upper())
        if path is None:
            path = data_path(directory / (name + ".DBF"), "")
        path = path.resolve()
        if path not in tables:
            try:
                tables[path] = Table.read(path, recover=False), None
            except (OSError, ValueError) as error:
                tables[path] = None, str(error)
        table, error = tables[path]
        key = path, entry.record
        result = {"dbf": str(path)}
        results[position] = result
        if error is not None:
            result.update(status="table_unavailable", detail=error)
            continue
        if key in blocked:
            result["status"] = "blocked_by_later_entry"
            continue

        status, detail = check_record(table, entry, observed, key)
        result["status"] = status
        if detail is not None:
            result["detail"] = detail
        if status not in ("matches_before", "matches_after"):
            blocked.add(key)
    return results


def check_record(table, entry, observed, key):
    if entry.record > len(table.records):
        return "record_unavailable", None
    row = table.records[entry.record - 1]
    if entry.before is None and entry.after is None:
        return "no_images", None
    try:
        before, after = record_images(table.fields, entry)
        current = observed[key] if key in observed else physical_state(table, row)
    except IncompleteImage:
        return "incomplete_image", None
    except ValueError as error:
        return "invalid_value", str(error)
    if current == before:
        observed[key] = before
        return "matches_before", None
    if current == after:
        observed[key] = before
        return "matches_after", None
    return "conflict", None
