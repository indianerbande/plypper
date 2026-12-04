"""Resume an interrupted DOS session before accepting an ObjectDB logon."""

from hashlib import sha256
import json
import re

from .objectdb import db_close, db_error, db_open, flush_areas, get
from .objectdb_concurrency import WriterBusy
from .objectdb_log_restore import recover_log
from .objectdb_native_log import read_native_log
from .objectdb_recovery import native_receipt_path
from .storage import FilePaths, data_path


LOG_NAME = re.compile(r"OD[0-9]{6}")
RECEIPT_KEY = re.compile(r"(?:[1-9][0-9]*:)?OD[0-9]{6}")


def native_log_paths(database, session):
    if not LOG_NAME.fullmatch(session.log_name):
        raise ValueError(f"Invalid native log name in the user catalog: {session.log_name!r}")
    directory = FilePaths.native(get(database, "LOGPATH") or get(database, "DBPATH") or "").resolve()
    paths = tuple(data_path(directory / (session.log_name + extension), "") for extension in (".LOG", ".ODB"))
    if any(path.resolve().parent != directory for path in paths):
        raise ValueError("A native ObjectDB log resolves outside LOG PATH")
    return paths


def file_version(path):
    try:
        info = path.stat()
    except FileNotFoundError:
        return None
    if not path.is_file():
        raise ValueError(f"Not a native ObjectDB log file: {path}")
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def native_generation(paths):
    versions = tuple(file_version(path) for path in paths)
    if not any(version is not None for version in versions):
        return None
    digest = sha256(repr(versions).encode("ascii"))
    for path, version in zip(paths, versions):
        if version is not None:
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(65536), b""):
                    digest.update(block)
    if tuple(file_version(path) for path in paths) != versions:
        raise ValueError("The DOS log changed while it was being read")
    return digest.hexdigest()


def read_receipts(path):
    try:
        data = json.loads(path.read_bytes())
    except FileNotFoundError:
        return {}
    if not isinstance(data, dict) or any(
        not RECEIPT_KEY.fullmatch(name) or not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest)
        for name, digest in data.items()
    ):
        raise ValueError(f"Invalid ObjectDB native log receipts: {path}")
    return data


def needs_processing(log_name, user_key, generation, receipts):
    return generation is not None and generation not in (receipts.get(log_name), receipts.get(user_key))


def finish_logon(vm, database, session):
    try:
        paths = native_log_paths(database, session)
        if not session.was_active and not any(path.exists() for path in paths):
            return True

        # Opening the temporary recovery connection also resolves any earlier
        # interrupted Plypper publication, including its DOS log receipt.
        if not db_open(vm, database):
            return False
        try:
            receipt_path = native_receipt_path(database)
            user_key = f"{session.record}:{session.log_name}"
            with database.concurrency.view():
                generation = native_generation(paths)
                receipts = read_receipts(receipt_path)
                if not needs_processing(session.log_name, user_key, generation, receipts):
                    if session.was_active:
                        session.transaction_flag(False)
                    return True

            with database.concurrency.write():
                generation = native_generation(paths)
                receipts = read_receipts(receipt_path)
                if not needs_processing(session.log_name, user_key, generation, receipts):
                    if session.was_active:
                        session.transaction_flag(False)
                    return True

                key = session.log_name if session.was_active else user_key
                receipts[key] = generation
                receipt = receipt_path, json.dumps(receipts, sort_keys=True).encode("ascii")
                if not session.was_active:
                    # An old file left by a completed DOS session cannot become
                    # pending when a later Plypper transaction sets F5. Only
                    # this user is inactive. DOS can reuse the same log name.
                    flush_areas(database, (), receipt=receipt)
                    return True

                if not all(path.is_file() for path in paths):
                    raise ValueError("An interrupted DOS transaction requires both .LOG and .ODB")
                log = paths[0]
                records = read_native_log(log)
                if native_generation(paths) != generation:
                    raise ValueError("The DOS log changed while it was being read")
                return recover_log(vm, database, str(log), records=records, receipt=receipt) is not False
        finally:
            db_close(vm, database)
    except WriterBusy:
        db_error(vm, 952, "Unable to secure update access", get(database, "NAME"))
        return False
    except (OSError, ValueError) as error:
        db_error(vm, 913, f"Error on rollback ({error})", "LOGON")
        return False
