"""Encode CA-Clipper SDF and DELIMITED database exchange records."""

from decimal import Decimal, InvalidOperation
import re

from .dates import ClipperDate


NUMBER = re.compile(rb"\s*[-+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)")


def delimiters(quote):
    if quote is None:
        return b" ", b""
    if not isinstance(quote, str) or len(quote) != 1:
        raise ValueError("DELIMITED WITH requires one character")
    return b",", quote.encode("cp437")


def export_line(table, record, fields, format_name, quote):
    parts = []
    separator, enclosure = delimiters(quote) if format_name == "DELIMITED" else (b"", b"")
    for field in fields:
        raw = bytes(record[field.span])
        if field.kind == "L" or (field.kind == "N" and b"*" not in raw):
            raw = field.encode(field.decode(raw))
        if format_name == "DELIMITED":
            if field.kind == "C":
                raw = enclosure + raw.rstrip(b" ") + enclosure
            else:
                raw = raw.strip(b" ")
        parts.append(raw)
    return separator.join(parts) + b"\r\n"


def import_record(table, line, format_name, quote):
    record = bytearray(b" " * table.record_size)
    if format_name == "DELIMITED":
        separator, enclosure = delimiters(quote)
    for field in table.fields:
        if format_name == "SDF":
            raw, line = line[:field.length], line[field.length:]
        elif field.kind == "C" and enclosure and line.startswith(enclosure):
            raw, closing, suffix = line[1:].partition(enclosure)
            line = suffix.partition(separator)[2] if closing else b""
        else:
            raw, _, line = line.partition(separator)
        if field.kind == "C":
            record[field.span] = raw[:field.length].ljust(field.length)
        elif field.kind == "N":
            match = NUMBER.match(raw)
            try:
                value = Decimal(match[0].strip().decode("ascii")) if match else 0
                record[field.span] = field.encode(value)
            except (InvalidOperation, ValueError):
                record[field.span] = b"*" * field.length
        elif field.kind == "L":
            record[field.span] = field.encode(raw.strip()[:1].upper() in (b"T", b"Y"))
        elif field.kind == "D":
            date = ClipperDate.from_dbf(raw.strip())
            record[field.span] = field.encode(date)
    return record
