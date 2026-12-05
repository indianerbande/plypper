"""Write complete binary files through an atomic replacement."""

from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
import os
from uuid import uuid4
from zipfile import BadZipFile, ZIP_STORED, ZipFile


def data_path(name, suffix):
    path = Path(name)
    if suffix and not path.suffix:
        path = path.with_suffix(suffix)
    if not path.exists() and path.parent.is_dir():
        matches = [p for p in path.parent.iterdir() if p.name.casefold() == path.name.casefold()]
        if len(matches) > 1:
            raise ValueError(f"Ambiguous DOS file name: {name}")
        if matches:
            return matches[0]
    return path


class FilePaths:
    def __init__(self):
        self.default = ""
        self.search = ""

    def set(self, option, value=None):
        if option == 6:
            previous = self.search
            if isinstance(value, str):
                self.search = value.partition(" ")[0]
        elif option == 7:
            previous = self.default
            if isinstance(value, str):
                self.default = value
        else:
            return None
        return previous

    @staticmethod
    def native(name):
        path = Path(name.replace("\\", "/"))
        root = Path(path.anchor)
        for part in path.parts[bool(path.anchor):]:
            root = data_path(root / part, "")
        return root

    def candidates(self, name, suffix):
        name = os.fspath(name).replace("\\", "/")
        if "/" in name or Path(name).drive:
            yield data_path(self.native(name), suffix)
            return
        yield data_path(self.native(self.default) / name, suffix)
        for directory in re.split("[;,]", self.search):
            if directory:
                yield data_path(self.native(directory) / name, suffix)

    def location(self, name, suffix, *, search=False):
        candidates = self.candidates(name, suffix)
        primary = next(candidates)
        if not search or primary.is_file():
            return primary.resolve()
        return next((path for path in candidates if path.is_file()), primary).resolve()


def atomic_write(path, contents):
    temporary = None
    try:
        with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(contents)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def journal_path(table):
    return table.with_name(f".{table.name}.plypper-journal")


DOS_BACKUPS = (".~BF", ".~BT", ".~BR")
SAME_STEM_COMPANIONS = (".DBT", ".DBV", ".FPT", *DOS_BACKUPS, ".IDX", *(f".NT{i}" for i in range(10)),
                        *(f".K{i:02}" for i in range(1, 100)))


def journal_member(table, name):
    return (Path(name).name == name and name not in ("", ".", "..")
            and (name == table.name or Path(name).suffix.upper() in (".DBT", ".FPT", ".NTX", ".CDX", ".NDX", ".MDX")
                 or (Path(name).stem.casefold() == table.stem.casefold() and Path(name).suffix.upper() in SAME_STEM_COMPANIONS)))


def distributed_member(table, path):
    if not path.is_absolute() or path != path.resolve() or ":" in path.name:
        return False
    companion = path.parent == table.parent and path.stem.casefold() == table.stem.casefold()
    return path == table or path.suffix.upper() in (".NTX", ".CDX", ".NDX", ".MDX") or (companion and path.suffix.upper() in SAME_STEM_COMPANIONS)


def recovery_marker(table, path):
    owner = sha256(os.fsencode(table)).hexdigest()[:20]
    return path.with_name(f".{path.name}.{owner}.plypper-recovery")


def write_journal(journal, originals, *, transaction=None):
    temporary = None
    try:
        with NamedTemporaryFile(dir=journal.parent, delete=False) as stream:
            temporary = Path(stream.name)
            with ZipFile(stream, "w", ZIP_STORED) as archive:
                if transaction is not None:
                    archive.writestr("paths.json", json.dumps({
                        "transaction": transaction,
                        "paths": [str(path) for path, _ in originals],
                    }))
                for index, (path, previous) in enumerate(originals):
                    folder = "present" if previous is not None else "absent"
                    member = str(index) if transaction is not None else path.name
                    archive.writestr(f"{folder}/{member}", previous or b"")
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(journal)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def restore_files(originals):
    for path, previous in reversed(originals):
        if previous is None:
            path.unlink(missing_ok=True)
        else:
            atomic_write(path, previous)


def read_distributed_journal(archive, table):
    manifest = json.loads(archive.read("paths.json"))
    if not isinstance(manifest, dict):
        raise ValueError("Invalid DBF recovery manifest")
    transaction, paths = manifest.get("transaction"), manifest.get("paths")
    if (not isinstance(transaction, str) or not re.fullmatch(r"[a-f0-9]{32}", transaction)
            or not isinstance(paths, list) or not all(isinstance(name, str) for name in paths)):
        raise ValueError("Invalid DBF recovery paths")
    paths = [Path(name) for name in paths]
    if (len(paths) < 2 or len(set(paths)) != len(paths) or paths[-1] != table
            or not all(distributed_member(table, path) for path in paths)):
        raise ValueError("Invalid distributed DBF recovery journal")
    markers = [recovery_marker(table, path) for path in paths if path.parent != table.parent]
    if any(not marker.is_file() or marker.read_bytes() != transaction.encode("ascii") for marker in markers):
        raise ValueError("Missing authorization for distributed DBF recovery")
    return read_numbered_members(archive, paths), markers


def read_numbered_members(archive, paths):
    names = archive.namelist()
    if len(names) != len(paths) + 1 or len(set(names)) != len(names):
        raise ValueError("Invalid numbered recovery journal")
    originals = []
    for index, path in enumerate(paths):
        present, absent = f"present/{index}", f"absent/{index}"
        if (present in names) == (absent in names):
            raise ValueError("Incomplete distributed DBF recovery journal")
        if present in names:
            previous = archive.read(present)
        else:
            if archive.getinfo(absent).file_size:
                raise ValueError("Invalid absent member in DBF recovery journal")
            previous = None
        originals.append((path, previous))
    return originals


def read_sibling_journal(archive, table):
    originals = []
    names = set()
    for member in archive.infolist():
        folder, _, name = member.filename.partition("/")
        if (not journal_member(table, name) or name.casefold() in names
                or folder not in ("present", "absent") or (folder == "absent" and member.file_size)):
            raise ValueError("Invalid DBF recovery journal")
        names.add(name.casefold())
        originals.append((table.with_name(name), archive.read(member) if folder == "present" else None))
    if len(originals) < 2 or originals[-1][0].name != table.name:
        raise ValueError("Incomplete DBF recovery journal")
    return originals


def recover_table(table):
    """Undo an interrupted file group update before the DBF is opened."""
    table = table.resolve()
    journal = journal_path(table)
    if not journal.exists():
        return
    markers = []
    try:
        with ZipFile(journal) as archive:
            if "paths.json" in archive.namelist():
                originals, markers = read_distributed_journal(archive, table)
            else:
                originals = read_sibling_journal(archive, table)
    except (BadZipFile, ValueError) as exc:
        raise ValueError(f"Invalid DBF recovery journal: {journal}") from exc
    restore_files(originals)
    journal.unlink()
    for marker in markers:
        marker.unlink(missing_ok=True)


def atomic_write_group(files, table=None):
    """Install related file versions with one undo journal beside the DBF."""
    if table is not None:
        recover_table(table)
    if len(files) == 1:
        atomic_write(*files[0])
        return
    originals = [(path, path.read_bytes() if path.exists() else None) for path, _ in files]
    journal = None
    markers = []
    if table is not None:
        table = table.resolve()
        resolved = [(path.resolve(), previous) for path, previous in originals]
        paths = [path for path, _ in resolved]
        if (paths[-1] != table or len(set(paths)) != len(paths)
                or not all(distributed_member(table, path) for path in paths)):
            raise ValueError("Invalid files for DBF recovery")
        external = [path for path in paths if path.parent != table.parent]
        transaction = uuid4().hex if external else None
        journal = journal_path(table)
        try:
            for path in external:
                marker = recovery_marker(table, path)
                atomic_write(marker, transaction.encode("ascii"))
                markers.append(marker)
            write_journal(journal, resolved, transaction=transaction)
        except OSError:
            for marker in markers:
                marker.unlink(missing_ok=True)
            raise
    installed = []
    try:
        for (path, contents), original in zip(files, originals):
            atomic_write(path, contents)
            installed.append(original)
    except OSError:
        restore_files(installed)
        if journal is not None:
            journal.unlink()
        for marker in markers:
            marker.unlink(missing_ok=True)
        raise
    if journal is not None:
        journal.unlink()
    for marker in markers:
        marker.unlink(missing_ok=True)
